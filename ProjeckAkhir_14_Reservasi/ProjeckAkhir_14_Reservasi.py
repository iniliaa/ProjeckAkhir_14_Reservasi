import datetime
import re

def ui_struk(res):
    print("\n" + "=" * 40)
    print("         RESERVASI")
    print("=" * 40)
    print(f"ID Booking : {res['id']}")
    print(f"Nama       : {res['nama']}")
    print(f"Ruangan    : {res['ruangan']} ({ruangan[res['ruangan']]['tipe']})")
    print(f"Tanggal    : {res['tanggal']}")
    print(f"Jam        : {', '.join(HOUR_STR(h) for h in res['booked_hours'])}")
    print("-" * 40)
    print(f"Harga Paket : Rp{ruangan[res['ruangan']]['harga']}")
    if res.get("extra_hours", 0) > 0:
        print(f"Extra Jam   : {res['extra_hours']} x Rp{res['harga_extra_per_jam']}")
        print(f"Extra Total : Rp{res['extra_cost']}")
    print(f"Tax 10%     : Rp{res['tax']}")
    print(f"Service Fee : Rp{res['service']}")
    print("-" * 40)
    print(f"TOTAL        : Rp{res['total']}")
    print(f"STATUS       : {res['status']}")
    print("=" * 40)
    print("   TERIMA KASIH TELAH BERTRANSAKSI")
    print("     SIMPAN STRUK SEBAGAI BUKTI")
    print("=" * 40 + "\n")

USERNAME_ADMIN = "admin"
PASSWORD_ADMIN = "12345"

AVAILABLE_HOURS = [8,9,10,11,12,13,14,15,16]
def HOUR_STR(h): return f"{h:02d}:00"

HARGA_TIPE = {"STANDART":100000,"PREMIUM":200000,"EXECUTIVE":350000,"VIP":500000}

FASILITAS_PER_TIPE = {
    "STANDART": ["AC", "Kursi Biasa", "Meja Standar", "Stop Kontak"],
    "PREMIUM": ["AC", "Kursi Nyaman (Premium Seat)", "Meja Premium", "Proyektor", "Lampu Ambient", "Stop Kontak + USB Port"],
    "EXECUTIVE": ["AC", "Sofa Executive", "Meja Lebih Besar", "Smart TV", "Proyektor HD", "Speaker Mini", "Stop Kontak + USB"],
    "VIP": ["AC", "Sofa Premium", "Smart TV Besar", "Proyektor 4K", "Mini Bar / Snack Corner", "Lampu Ambient Premium", "Stop Kontak + USB Fast Charge"]
}

ruangan = {}
reservasi = []
users = {}

def parse_date(s):
    s = s.strip()
    fmts = ("%Y-%m-%d","%d-%m-%Y","%m/%d/%Y","%Y/%m/%d","%d/%m/%Y","%m-%d-%Y")
    for f in fmts:
        try:
            return datetime.datetime.strptime(s, f).date()
        except:
            continue
    return None

def tanggal_valid(d):
    return d >= datetime.date.today()

def validasi_nama(s):
    s = s.strip()
    return bool(s) and s.replace(" ", "").isalpha() and len(s) >= 3

def validasi_username_rules(u):
    if len(u) < 3: return "Username minimal 3 karakter."
    if not u.isalnum(): return "Username hanya boleh huruf & angka."
    return None

def validasi_password_rules(p):
    if len(p) < 8: return "Password minimal 8 karakter."
    if not re.search(r"[A-Za-z]", p) or not re.search(r"\d", p): return "Password harus mengandung huruf dan angka."
    return None

def generate_room_id(tipe):
    prefix = {"STANDART":"ST","PREMIUM":"PR","EXECUTIVE":"EX","VIP":"VP"}[tipe]
    n = 1
    while True:
        cid = f"{prefix}{n:02d}"
        if cid not in ruangan:
            return cid
        n += 1

def reindex_type(tipe):
    prefix = {"STANDART":"ST","PREMIUM":"PR","EXECUTIVE":"EX","VIP":"VP"}[tipe]
    ids = [rid for rid,info in ruangan.items() if info['tipe']==tipe]
    if not ids: return
    def num_suffix(rid): return int(re.sub(r'^[A-Z]+','',rid))
    ids_sorted = sorted(ids, key=num_suffix)
    new_map = {}
    n = 1
    for old in ids_sorted:
        new = f"{prefix}{n:02d}"
        if old != new:
            new_map[old] = new
        n += 1
    for old, new in new_map.items():
        ruangan[new+"_TMP"] = ruangan.pop(old)
        for r in reservasi:
            if r['ruangan'] == old:
                r['ruangan'] = new
    tmp_keys = [k for k in list(ruangan.keys()) if k.endswith("_TMP")]
    for tmp in tmp_keys:
        new = tmp.replace("_TMP","")
        ruangan[new] = ruangan.pop(tmp)

def generate_res_id():
    n = 1
    while True:
        rid = f"R{n:03d}"
        if not any(r['id']==rid for r in reservasi):
            return rid
        n += 1

def room_sorted_list():
    order = {"STANDART":1,"PREMIUM":2,"EXECUTIVE":3,"VIP":4}
    return sorted(ruangan.items(), key=lambda x:(order[x[1]['tipe']], x[1]['harga'], x[0]))

def show_rooms():
    data = room_sorted_list()
    if not data:
        print("Belum ada ruangan.")
        return
    print("\n=== DAFTAR RUANGAN ===")
    for rid, info in data:
        tipe = info["tipe"]
        fasilitas = ", ".join(FASILITAS_PER_TIPE.get(tipe, []))
        print(f"{rid} | {tipe} | Rp{info['harga']} / paket 3 jam")
        print(f"  Fasilitas : {fasilitas}")
    print("========================\n")

def show_schedule_for_date(date_obj):
    data = room_sorted_list()
    print(f"\nJADWAL UNTUK {date_obj.strftime('%Y-%m-%d')}:")
    for idr, info in data:
        booked_hours = []
        for r in reservasi:
            if r['ruangan']==idr and parse_date(r['tanggal'])==date_obj:
                booked_hours += r['hours']
        booked_hours = sorted(set(booked_hours))
        bh_display = []
        for h in booked_hours:
            if h in AVAILABLE_HOURS:
                bh_display.append(HOUR_STR(h))
            else:
                bh_display.append(f"{HOUR_STR(h)}(CLEAN)")
        available = []
        for h in AVAILABLE_HOURS:
            if h not in booked_hours:
                available.append(HOUR_STR(h))
        print(f"{idr} | {info['tipe'].upper()} | Booked: {bh_display or '-'} | Available: {available or '-'}")
    print()

def add_room_flow():
    while True:
        tipe = input("Tipe (STANDART/PREMIUM/EXECUTIVE/VIP) atau N/B/H/X: ").strip().upper()
        if tipe in ("N","B","H","X"): return tipe
        if tipe not in HARGA_TIPE:
            print("Tipe tidak valid."); continue
        new_id = generate_room_id(tipe)
        DEFAULT_CAP = {"STANDART":6, "PREMIUM":8, "EXECUTIVE":10, "VIP":12}
        ruangan[new_id] = {
            "tipe": tipe,
            "harga": HARGA_TIPE[tipe],
            "kapasitas": DEFAULT_CAP[tipe]
        }
        reindex_type(tipe)
        print(f"Berhasil tambah: {new_id} | {tipe} | Rp{HARGA_TIPE[tipe]}/(paket 3 jam)")
        while True:
            lagi = input("Tambah lagi? (Y/N) or N/B/H/X: ").strip().upper()
            if lagi in ("Y","N","B","H","X"): break
        if lagi == "Y": continue
        return lagi if lagi in ("N","B","H","X") else None

def edit_room_flow():
    while True:
        if not ruangan:
            print("Belum ada ruangan."); return None
        show_rooms()
        cmd = input("ID ruangan untuk edit atau N/B/H/X: ").strip().upper()
        if cmd in ("N","B","H","X"): return cmd
        if cmd not in ruangan:
            print("ID tidak ditemukan."); continue
        old = ruangan[cmd].copy()
        print(f"Edit {cmd} (tipe sekarang: {old['tipe']}, harga: Rp{old['harga']}/paket3jam)")
        new_tipe = input("Tipe baru (kosongkan jika tidak): ").strip().upper()
        if new_tipe:
            if new_tipe not in HARGA_TIPE:
                print("Tipe tidak valid. Edit dibatalkan."); continue
            new_id = generate_room_id(new_tipe)
            ruangan[new_id] = {"tipe": new_tipe, "harga": HARGA_TIPE[new_tipe]}
            for r in reservasi:
                if r['ruangan'] == cmd:
                    r['ruangan'] = new_id
            del ruangan[cmd]
            reindex_type(old['tipe'])
            reindex_type(new_tipe)
            print(f"{cmd} berubah menjadi {new_id} dengan tipe {new_tipe}")
        else:
            print("Tidak ada perubahan tipe.")
        while True:
            again = input("Edit lagi? (Y/N) or N/B/H/X: ").strip().upper()
            if again in ("Y","N","B","H","X"): break
        if again == "Y": continue
        return again

def delete_room_flow():
    while True:
        if not ruangan:
            print("Belum ada ruangan."); return None
        show_rooms()
        cmd = input("ID ruangan untuk hapus atau N/B/H/X: ").strip().upper()
        if cmd in ("N","B","H","X"): return cmd
        if cmd not in ruangan:
            print("ID tidak ditemukan."); continue
        aktif = any(r['ruangan']==cmd and parse_date(r['tanggal'])>=datetime.date.today() for r in reservasi)
        if aktif:
            print("Tidak dapat hapus: masih ada reservasi aktif pada ruangan ini."); continue
        kon = input("Yakin hapus? (Y/N): ").strip().upper()
        if kon == "Y":
            tipe_del = ruangan[cmd]['tipe']
            del ruangan[cmd]
            reindex_type(tipe_del)
            print("Ruangan dihapus dan tipe di-reindex.")
        while True:
            again = input("Hapus lagi? (Y/N) or N/B/H/X: ").strip().upper()
            if again in ("Y","N","B","H","X"): break
        if again == "Y": continue
        return again

def admin_view_reservations_flow():
    while True:
        if not reservasi:
            print("Belum ada reservasi."); return None
        print("\nDAFTAR RESERVASI (semua):")
        for r in reservasi:
            booked = ','.join(HOUR_STR(h) for h in r.get('booked_hours',[]))
            print(f"{r['id']} | {r.get('username','-')} | {r['nama']} | {r['tanggal']} | {booked} | {r['ruangan']} | Rp{r['total']} | {r['status']}")
        print()
        cmd = input("N-next B-back H-home X-logout atau Enter: ").strip().upper()
        if cmd in ("N","B","H","X"): return cmd
        return None

def admin_process_payment():
    while True:
        unpaid = [r for r in reservasi if r['status'] == "UNPAID"]
        if not unpaid:
            print("Tidak ada reservasi belum dibayar.")
            return None
        print("\nReservasi belum dibayar:")
        for r in unpaid:
            booked = ','.join(HOUR_STR(h) for h in r.get('booked_hours', []))
            print(f"{r['id']} | {r.get('username','-')} | {r['nama']} | {r['tanggal']} "
                  f"| {booked} | {r['ruangan']} | Rp{r['total']}")
        cmd = input("Masukkan ID untuk proses pembayaran atau N/B/H/X: ").strip().upper()
        if cmd in ("N","B","H","X"):
            return cmd
        found = next((r for r in reservasi if r['id'] == cmd and r['status'] == "UNPAID"), None)
        if not found:
            print("ID tidak ditemukan atau sudah dibayar.")
            continue
        print(f"\nTotal tagihan: Rp{found['total']}")
        while True:
            cara = input("Metode pembayaran (cash/transfer) atau B untuk batal: ").strip().lower()
            if cara == "b":
                found["status"] = "REJECTED"
                found["notif"] = "Pembayaran ditolak"
                print("Pembayaran dibatalkan oleh admin.")
                break
            if cara not in ("cash", "transfer"):
                print("Metode tidak valid.")
                continue
            uang = input("Masukkan nominal bayar (angka): ").strip()
            if not uang.isdigit():
                print("Nominal harus angka.")
                continue
            uang = int(uang)
            if uang < found['total']:
                print("Nominal kurang. Pembayaran ditolak.")
                found["notif"] = "Pembayaran ditolak"
                continue
            kembalian = uang - found['total']
            found['status'] = "PAID"
            found['payment'] = {
                "method": cara,
                "paid_amount": uang,
                "change": kembalian
            }
            found["notif"] = "Pembayaran dikonfirmasi"
            print("Pembayaran sukses. Kembalian: Rp{}".format(kembalian))
            print("\n========================================")
            print("             STRUK PEMBAYARAN           ")
            print("========================================")
            print(f"ID Booking   : {found['id']}")
            print(f"Nama         : {found['nama']}")
            print(f"Ruangan      : {found['ruangan']} ({ruangan[found['ruangan']]['tipe']})")
            print(f"Fasilitas   : {', '.join(FASILITAS_PER_TIPE[ruangan[found['ruangan']]['tipe']])}")
            print(f"Tanggal      : {found['tanggal']}")
            print(f"Jam          : {', '.join(HOUR_STR(h) for h in found.get('booked_hours', []))}")
            print("----------------------------------------")
            print(f"Total Tagihan: Rp{found['total']}")
            print(f"Pembayaran   : Rp{uang}")
            print(f"Kembalian    : Rp{kembalian}")
            print("----------------------------------------")
            print("Status       : LUNAS")
            print("========================================\n")
            break
        return None

def admin_report_flow():
    total_income = sum(r['total'] for r in reservasi if r['status']=="PAID")
    usage = {}
    for r in reservasi:
        usage[r['ruangan']] = usage.get(r['ruangan'], 0) + 1
    print(f"\nTOTAL PENDAPATAN (LUNAS): Rp{total_income}")
    print("USAGE PER RUANGAN (SEMUA BOOKING):")
    for rid, count in usage.items():
        print(f"{rid}: {count} booking")
    input("Tekan Enter untuk kembali.")
    return None

def admin_menu():
    menus = [
        "Lihat Ruangan",
        "Tambah Ruangan",
        "Edit Ruangan",
        "Hapus Ruangan",
        "Lihat Reservasi",
        "Proses Pembayaran",
        "Laporan",
        "Kembali"
    ]
    while True:
        print("\n" + "=" * 40)
        print("         MENU ADMIN")
        print("=" * 40)
        for i, m in enumerate(menus, 1):
            print(f"{i}. {m}")
        print("-" * 40)
        pilih = input("Pilih opsi (1-8): ").strip()
        if not pilih.isdigit():
            print("\nINPUT TIDAK VALID")
            print("Masukkan angka 1 - 8 saja")
            print("-" * 40)
            continue
        pilih = int(pilih)
        if pilih == 1:
            show_rooms()
        elif pilih == 2:
            res = add_room_flow()
            if res == "X":
                return "logout"
        elif pilih == 3:
            res = edit_room_flow()
            if res == "X":
                return "logout"
        elif pilih == 4:
            res = delete_room_flow()
            if res == "X":
                return "logout"
        elif pilih == 5:
            res = admin_view_reservations_flow()
            if res == "X":
                return "logout"
        elif pilih == 6:
            res = admin_process_payment()
            if res == "X":
                return "logout"
        elif pilih == 7:
            admin_report_flow()
        elif pilih == 8:
            print("\n" + "=" * 40)
            print("     TERIMA KASIH - LOGOUT")
            print("=" * 40 + "\n")
            return None
        else:
            print("\nPilihan tidak tersedia (1-8)")
            print("-" * 40)


def hours_conflict(tanggal, room_id, hours_needed):
    for r in reservasi:
        if r['ruangan'] != room_id: continue
        if parse_date(r['tanggal']) != tanggal: continue
        if set(hours_needed) & set(r['hours']): return True
    return False

def user_book_flow(username=None):
    while True:
        print("\n" + "=" * 40)
        print(" INPUT DATA PEMESAN ".center(40))
        print("=" * 40)
        nama = input("Nama pemesan atau N/B/H/X: ").strip()
        if nama.upper() in ("N","B","H","X"): 
            return nama.upper()
        if not validasi_nama(nama):
            print("Nama tidak valid (huruf & min 3 karakter).")
            continue
        break

    while True:
        print("\n" + "=" * 40)
        print(" INPUT TANGGAL RESERVASI ".center(40))
        print("=" * 40)
        tanggal_in = input("Format: YYYY-MM-DD / DD-MM-YYYY / MM/DD/YYYY\nMasukkan tanggal atau N/B/H/X: ").strip()
        if tanggal_in.upper() in ("N","B","H","X"): 
            return tanggal_in.upper()
        d = parse_date(tanggal_in)
        if not d:
            print("Format tanggal tidak dikenali.")
            continue
        if not tanggal_valid(d):
            print("Tanggal sudah lewat hari ini.")
            continue
        break

    while True:
        show_schedule_for_date(d)
        print("\n" + "=" * 40)
        print(" PILIH RUANGAN ".center(40))
        print("=" * 40)
        idr = input("Masukkan ID ruangan atau N/B/H/X: ").strip().upper()
        if idr in ("N","B","H","X"): 
            return idr
        if idr not in ruangan:
            print("ID ruangan tidak ditemukan.")
            continue
        info = ruangan[idr]
        tipe = info["tipe"]
        print("\n" + "=" * 40)
        print(" DETAIL RUANGAN ".center(40))
        print("=" * 40)
        print(f"ID Ruangan : {idr}")
        print(f"Tipe       : {tipe}")
        print(f"Harga      : Rp{info['harga']} (paket 3 jam)")
        print(f"Fasilitas  : {', '.join(FASILITAS_PER_TIPE.get(tipe, []))}")
        print("=" * 40 + "\n")


        while True:
            orang_in = input("Jumlah orang hadir: ").strip()
            if not orang_in.isdigit():
                print("Harus angka."); continue
            jumlah_orang = int(orang_in)
            kapasitas = ruangan[idr]["kapasitas"]
            if jumlah_orang > kapasitas:
                print(f"Ruangan ini maksimal {kapasitas} orang. Jumlah orang terlalu banyak.")
                continue
            break
        while True:
            available_hours = get_available_start_hours(d, idr)
            if not available_hours:
                print("Tidak ada jam yang tersedia untuk ruangan ini pada tanggal tersebut.")
                continue
            print("Available start hours:", ", ".join(HOUR_STR(h) for h in available_hours))
            sh = input("Masukkan jam mulai (contoh 09:00) atau N/B/H/X: ").strip()
            if sh.upper() in ("N","B","H","X"):
                return sh.upper()
            try:
                h = int(sh.split(":")[0])
            except:
                print("Format jam salah. Contoh 09:00")
                continue
            if h not in AVAILABLE_HOURS:
                print("Jam mulai tidak tersedia.")
                continue
            dur = 3
            hours_needed = [h, h+1, h+2]
            if hours_conflict(d, idr, hours_needed):
                print("Jam tersebut bentrok dengan booking lain.")
                continue
            harga_paket, tax, service, total = calculate_price(idr)
            id_res = generate_res_id()
            reservasi.append({
                "id": id_res,
                "username": username,
                "nama": nama,
                "tanggal": d.strftime("%Y-%m-%d"),
                "hours": hours_needed,
                "booked_hours": hours_needed,
                "jumlah_orang": jumlah_orang,
                "duration": 3,
                "ruangan": idr,
                "harga_paket": harga_paket,
                "tax": tax,
                "service": service,
                "total": total,
                "notif": "Menunggu konfirmasi admin",
                "status": "UNPAID",
                "payment": None
            })
            print("\n========================================")
            print("          STRUK PEMESANAN SEMENTARA     ")
            print("========================================")
            print(f"ID Booking     : {id_res}")
            print(f"Nama Pemesan   : {nama}")
            print(f"Username       : {username if username else '-'}")
            print("\n=== DETAIL RUANGAN ===")
            print(f"ID Ruangan     : {idr}")
            print(f"Tipe Ruangan   : {ruangan[idr]['tipe']}")
            print(f"Fasilitas      : {', '.join(FASILITAS_PER_TIPE[ruangan[idr]['tipe']])}")
            print(f"Kapasitas Max  : {ruangan[idr]['kapasitas']} Orang")
            print(f"Harga Paket    : Rp{ruangan[idr]['harga']} (3 jam)")
            print("\n=== DETAIL BOOKING ===")
            print(f"Tanggal        : {d.strftime('%Y-%m-%d')}")
            print(f"Jam            : {', '.join(HOUR_STR(hh) for hh in hours_needed)}")
            print(f"Durasi         : 3 Jam (Paket)")
            print("\n=== RINCIAN BIAYA ===")
            print(f"Harga Paket    : Rp{harga_paket}")
            print(f"PPN 10%        : Rp{tax}")
            print(f"Service Fee    : Rp{service}")
            print(f"TOTAL BAYAR    : Rp{total}")
            print("========================================\n")
            while True:
                again = input("Pesan lagi? (Y/N): ").strip().upper()
                if again == "Y":
                    return "REPEAT"
                elif again == "N":
                    print("Reservasi selesai.")
                    return None
                elif again == "X":
                    return "X"
                else:
                    print("Jawab Y atau N.")

def get_available_start_hours(tanggal, room_id):
    booked = []
    cleaning = []
    for r in reservasi:
        if r['ruangan'] == room_id and parse_date(r['tanggal']) == tanggal:
            booked += r.get('booked_hours', [])
            hours_all = r.get('hours', [])
            cleaning += [h for h in hours_all if h not in r.get('booked_hours', [])]
    blocked = set(booked) | set(cleaning)
    available = [h for h in AVAILABLE_HOURS if h not in blocked]
    return available

def calculate_price(room_id):
    harga_paket = ruangan[room_id]['harga']
    tax = int(harga_paket * 0.10)
    service = 5000
    total = harga_paket + tax + service
    return harga_paket, tax, service, total

def user_edit_reservation(username):
    user_res = [r for r in reservasi if r.get('username') == username]
    if not user_res:
        print("Tidak ada reservasi milik Anda.")
        return None
    r = user_res[0]
    while True:
        print("\n=== MENU EDIT RESERVASI ===")
        print("N=Next | B=Back | H=Home | X=Exit")
        print("--------------------------------------")
        print(f"ID Reservasi  : {r['id']}")
        print(f"Tanggal       : {r['tanggal']}")
        print(f"Jam Mulai     : {HOUR_STR(r['booked_hours'][0])}")
        print(f"Durasi        : {r['duration']} jam")
        print(f"Ruangan       : {r['ruangan']}")
        print("--------------------------------------")
        print("1. Edit Tanggal")
        print("2. Edit Jam Mulai")
        print("3. Edit Tipe Ruangan")
        print("4. Selesai & Simpan")
        pilih = input("Pilih bagian yang ingin diedit atau N/B/H/X: ").strip().upper()
        if pilih in ("N","B","H","X"):
            return pilih
        if pilih == "1":
            new_date_in = input("Tanggal baru (YYYY-MM-DD / DD-MM-YYYY / MM/DD/YYYY): ").strip()
            d = parse_date(new_date_in)
            if not d:
                print("Format tanggal tidak valid.")
                continue
            if not tanggal_valid(d):
                print("Tanggal tidak boleh lewat dari hari ini.")
                continue
            r["tanggal"] = d.strftime("%Y-%m-%d")
            r["hours"] = r["booked_hours"]
            print("Tanggal berhasil diperbarui.")
            harga_paket, tax, service, total = calculate_price(r["ruangan"])
            r["harga_paket"] = harga_paket
            r["tax"] = tax
            r["service"] = service
            r["total"] = total
            r["status"] = "UNPAID"
            r["payment"] = None
        elif pilih == "2":
            print("Jam tersedia:", ", ".join(HOUR_STR(h) for h in AVAILABLE_HOURS))
            jm_in = input("Jam mulai baru (contoh 09 atau 09:00): ").strip()
            try:
                jm = int(jm_in.split(":")[0])
            except:
                print("Format jam salah.")
                continue
            if jm not in AVAILABLE_HOURS:
                print("Jam tidak tersedia.")
                continue
            dur = 3
            hours_needed = [jm + i for i in range(dur)]
            if hours_conflict(parse_date(r["tanggal"]), r["ruangan"], hours_needed):
                print("Jam tersebut bentrok dengan reservasi lain.")
                continue
            r["booked_hours"] = hours_needed
            r["hours"] = hours_needed
            print("Jam mulai berhasil diperbarui.")
            harga_paket, tax, service, total = calculate_price(r["ruangan"])
            r["harga_paket"] = harga_paket
            r["tax"] = tax
            r["service"] = service
            r["total"] = total
            r["status"] = "UNPAID"
            r["payment"] = None
        elif pilih == "3":
            print("Tipe ruangan tersedia: STANDART / PREMIUM / EXECUTIVE / VIP")
            new_tipe = input("Masukkan tipe ruangan baru: ").strip().upper()
            if new_tipe not in HARGA_TIPE:
                print("Tipe tidak valid.")
                continue
            candidates = [rid for rid, info in ruangan.items() if info["tipe"] == new_tipe]
            if not candidates:
                print("Tidak ada ruangan tipe tersebut.")
                continue
            r["ruangan"] = candidates[0]
            print("Tipe ruangan berhasil diperbarui.")
            harga_paket, tax, service, total = calculate_price(r["ruangan"])
            r["harga_paket"] = harga_paket
            r["tax"] = tax
            r["service"] = service
            r["total"] = total
            r["status"] = "UNPAID"
            r["payment"] = None
        elif pilih == "4":
            print("Perubahan disimpan.")
            return None
        else:
            print("Pilihan tidak valid.")

def user_request_payment(username):
    my_unpaid = [r for r in reservasi if r.get('username')==username and r['status']=="UNPAID"]
    if not my_unpaid:
        print("Tidak ada reservasi belum dibayar."); return None
    print("Reservasi belum dibayar Anda:")
    for r in my_unpaid:
        print(f"{r['id']} | {r['tanggal']} | {', '.join(HOUR_STR(h) for h in r.get('booked_hours',[]))} | {r['ruangan']} | Rp{r['total']}")
    print("Pembayaran akan diproses oleh admin. Silakan hubungi admin atau tunggu admin proses pembayaran.")
    return None

def user_cancel_flow(username):
    future_res = [r for r in reservasi if parse_date(r['tanggal']) >= datetime.date.today() and (username is None or r.get('username')==username)]
    if not future_res:
        print("Tidak ada reservasi aktif."); return None
    for r in future_res:
        print(f"{r['id']} | {r.get('username','-')} | {r['nama']} | {r['tanggal']} | {', '.join(HOUR_STR(h) for h in r.get('booked_hours',[]))} | {r['ruangan']} | {r['status']}")
    while True:
        cmd = input("Masukkan ID reservasi untuk batal atau N/B/H/X: ").strip().upper()
        if cmd in ("N","B","H","X"): return cmd
        found = next((r for r in reservasi if r['id']==cmd and (username is None or r.get('username')==username)), None)
        if not found:
            print("ID tidak ditemukan."); continue
        kon = input("Yakin batal? (Y/N): ").strip().upper()
        if kon == "Y":
            reservasi.remove(found)
            print("Reservasi dibatalkan.")
        while True:
            again = input("Batal lagi? (Y/N) or N/B/H/X: ").strip().upper()
            if again in ("Y","N","B","H","X"): break
        if again == "Y": continue
        return again

def user_menu(username):
    index = 0
    menus = [
        "Lihat Jadwal",
        "Buat Reservasi",
        "Edit Reservasi",
        "Request Pembayaran",
        "Batal Reservasi",
        "Kembali"
    ]
    while True:
        print("\n" + "="*58)
        print(f"                MENU USER – {username.upper()}")
        print("="*58)
        for i, m in enumerate(menus, 1):
            marker = "▶" if i-1 == index else "  "
            print(f"{marker} {i}. {m}")
        print("-"*58)
        my_res = [r for r in reservasi if r.get('username') == username]
        if my_res:
            notif_shown = False
            for r in my_res:
                if r.get("notif"):
                    print(f"🔔 {r['id']} → {r['notif']}")
                    notif_shown = True
            if not notif_shown:
                print("🔔 Tidak ada notifikasi baru.")
        else:
            print("🔔 Tidak ada notifikasi baru.")
        print("="*58)
        print("Navigasi: N-next | B-back | H-home | X-logout")
        pilih = input("Masukkan perintah atau angka menu: ").strip().upper()
        pilihan = None
        if pilih == "N":
            index = (index + 1) % len(menus)
            pilihan = index + 1
        elif pilih == "B":
            index = (index - 1) % len(menus)
            pilihan = index + 1
        elif pilih == "H":
            index = 0
            pilihan = 1
        elif pilih == "X":
            return "logout"
        elif pilih.isdigit():
            pilihan = int(pilih)
            index = (pilihan - 1) % len(menus)
        else:
            print("Input tidak valid.")
            continue
        if pilihan == 1:
            d_in = input("Tanggal (YYYY-MM-DD): ").strip()
            if d_in.upper() in ("N","B","H","X"):
                if d_in == "X": return "logout"
                continue
            d = parse_date(d_in)
            if not d: print("Format salah."); continue
            if not tanggal_valid(d): print("Sudah lewat."); continue
            show_schedule_for_date(d)
        elif pilihan == 2:
            while True:
                res = user_book_flow(username)
                if res == "REPEAT": continue
                if res == "X": return "logout"
                break
        elif pilihan == 3:
            res = user_edit_reservation(username)
            if res == "X": return "logout"
        elif pilihan == 4:
            res = user_request_payment(username)
            if res == "X": return "logout"
        elif pilihan == 5:
            res = user_cancel_flow(username)
            if res == "X": return "logout"
        elif pilihan == 6:
            return None

def register_user():
    print("\n" + "=" * 40)
    print("          REGISTRASI - USER")
    print("=" * 40)
    print(" Syarat Password:")
    print(" - Minimal 8 karakter")
    print(" - Mengandung huruf & angka")
    print("-" * 40)

    while True:
        username = input("Buat Username (B = kembali): ").strip()
        if username.upper() == "B":
            return None
        err = validasi_username_rules(username)
        if err:
            print(err)
            continue
        if username in users:
            print("Username sudah digunakan")
            continue
        while True:
            password = input("Buat Password: ").strip()
            errp = validasi_password_rules(password)
            if errp:
                print(errp)
                continue
            break
        users[username] = password
        print("\n" + "-" * 40)
        print("  REGISTRASI BERHASIL")
        print("  Silakan login kembali")
        print("-" * 40 + "\n")
        return username


def login_user():
    print("\n" + "=" * 40)
    print("       LOGIN - USER")
    print("=" * 40)
    while True:
        username = input("Username (B = kembali): ").strip()
        if username.upper() == "B":
            return None
        if username not in users:
            print("Username tidak terdaftar")
            continue
        password = input("Password: ").strip()
        if users[username] != password:
            print("Password salah")
            continue
        print("\n" + "-" * 40)
        print(f" LOGIN BERHASIL - {username}")
        print("-" * 40 + "\n")
        return username


def admin_login_prompt():
    print("\n" + "=" * 40)
    print("       LOGIN - ADMIN")
    print("=" * 40)
    while True:
        pw = input("Password Admin (B = kembali): ").strip()
        if pw.upper() == "B":
            return None
        if pw != PASSWORD_ADMIN:
            print("Password salah")
            continue
        print("\n" + "-" * 40)
        print("  LOGIN ADMIN BERHASIL")
        print("-" * 40 + "\n")
        return "admin"


def main_menu():
    while True:
        print("\n" + "=" * 40)
        print("     SISTEM RESERVASI RUANG")
        print("=" * 40)
        print("1. Login User")
        print("2. Register User")
        print("3. Login Admin")
        print("4. Keluar")
        print("-" * 40)
        cmd = input("Pilih opsi (1-4): ").strip()
        if cmd == "1":
            username = login_user()
            if username:
                out = user_menu(username)
                if out == "logout":
                    print("\nAnda telah logout")
            continue
        elif cmd == "2":
            register_user()
            continue
        elif cmd == "3":
            who = admin_login_prompt()
            if who == "admin":
                out = admin_menu()
                if out == "logout":
                    print("\nAdmin logout")
            continue
        elif cmd == "4":
            print("\n" + "=" * 40)
            print("   TERIMA KASIH")
            print("   PROGRAM DITUTUP")
            print("=" * 40 + "\n")
            break
        else:
            print("\nInput tidak valid (1-4)")

if __name__ == "__main__":
    ruangan["ST01"] = {"tipe":"STANDART","harga":HARGA_TIPE["STANDART"], "kapasitas": 6}
    ruangan["PR01"] = {"tipe":"PREMIUM","harga":HARGA_TIPE["PREMIUM"], "kapasitas": 8}
    ruangan["EX01"] = {"tipe":"EXECUTIVE","harga":HARGA_TIPE["EXECUTIVE"], "kapasitas": 10}
    ruangan["VP01"] = {"tipe":"VIP","harga":HARGA_TIPE["VIP"], "kapasitas": 12}
    main_menu()