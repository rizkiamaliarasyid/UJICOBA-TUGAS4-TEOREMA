import time

class DistributedCluster:
    def __init__(self, mode="AP"):
        # Pilihan mode: 'CP' (Consistency + Partition Tolerance) atau 'AP' (Availability + Partition Tolerance)
        self.mode = mode
        # Data storage untuk masing-masing node
        self.nodes = {
            "A": {"data": {}},
            "B": {"data": {}},
            "C": {"data": {}}
        }
        # Status jaringan: True berarti terhubung, False berarti terputus (terpartisi)
        self.network_connected = True

    def write(self, node_id, key, value):
        print(f"\n[WRITE] Mencoba menulis {key}={value} lewat Node {node_id}...")
        
        if self.network_connected:
            # Kondisi Normal: Semua node berhasil diperbarui
            for n in self.nodes:
                self.nodes[n]["data"][key] = value
            print("-> [SUKSES] Data berhasil ditulis dan disinkronkan ke semua node.")
            return True
        else:
            # Kondisi Terjadi Partisi Jaringan (Network Partition)
            print("-> [WARNING] Terjadi partisi jaringan! Node tidak bisa saling berkomunikasi.")
            
            if self.mode == "AP":
                # Mode AP: Mengutamakan Availability. Node yang diakses tetap menerima tulisan data.
                self.nodes[node_id]["data"][key] = value
                print(f"-> [SUKSES (AP Mode)] Data ditulis HANYA di Node {node_id}. Node lain tidak terupdate.")
                return True
                
            elif self.mode == "CP":
                # Mode CP: Mengutamakan Consistency. Karena tidak bisa sinkron ke semua node, transaksi ditolak.
                print("-> [GAGAL (CP Mode)] Tulisan ditolak untuk menjaga konsistensi data!")
                return False

    def read(self, node_id, key):
        value = self.nodes[node_id]["data"].get(key, "KOSONG/TIDAK ADA")
        print(f"[READ] Membaca kunci '{key}' dari Node {node_id} -> Hasil: {value}")
        return value

    def simulate_partition(self, status: bool):
        self.network_connected = not status
        status_str = "TERUTUS (Partitioned)" if status else "NORMAL (Connected)"
        print(f"\n{'='*20}\nSTATUS JARINGAN: {status_str}\n{'='*20}")

# --- Fungsi untuk Menjalankan Skenario Pengujian ---
def jalankan_pengujian(mode_sistem):
    print(f"\n=== MEMULAI SIMULASI TEOREMA CAP (MODE: {mode_sistem}) ===")
    cluster = DistributedCluster(mode=mode_sistem)

    # 1. Kondisi Normal
    cluster.write(node_id="A", key="status", value="Aktif")
    cluster.read(node_id="A", key="status")
    cluster.read(node_id="B", key="status")

    # 2. Terjadi Gangguan/Partisi Jaringan (Partition Tolerance diuji)
    cluster.simulate_partition(status=True)

    # 3. Mencoba menulis data baru saat jaringan rusak
    cluster.write(node_id="A", key="status", value="Maintenance")

    # 4. Cek hasil pembacaan di node yang berbeda
    cluster.read(node_id="A", key="status")
    cluster.read(node_id="B", key="status")

if __name__ == "__main__":
    # Jalankan Pengujian untuk Sistem AP
    jalankan_pengujian("AP")
    
    print("\n\n" + "#"*50 + "\n\n")
    
    # Jalankan Pengujian untuk Sistem CP
    jalankan_pengujian("CP")