from datetime import datetime, timedelta
from pymongo import MongoClient


class Veritabani:
    def __init__(self, uri="mongodb://localhost:27017/", db_adi="kutuphane_otomasyonu"):
        self.client = MongoClient(uri)
        self.db = self.client[db_adi]

        # MongoDB Koleksiyonları (Tablo karşılıkları)
        self.kullanicilar = self.db["kullanicilar"]
        self.kitaplar = self.db["kitaplar"]
        self.odunc_islemleri = self.db["odunc_islemleri"]

        self.varsayilan_kayitlari_ekle()

    def kitap_guncelle(self, isbn, kitap_adi, yazar, kategori, raf_kodu, stok):
        try:
            sonuc = self.kitaplar.update_one(
                {"isbn": isbn},
                {"$set": {
                    "kitap_adi": kitap_adi,
                    "yazar": yazar,
                    "kategori": kategori,
                    "raf_kodu": raf_kodu,
                    "stok": int(stok)
                }}
            )
            if sonuc.matched_count == 0:
                return False, "Güncellenecek kitap (ISBN) bulunamadı!"
            return True, "Kitap bilgileri başarıyla güncellendi!"
        except Exception as e:
            return False, f"Güncelleme hatası: {e}"

    def kitap_sil(self, isbn):
        try:
            sonuc = self.kitaplar.delete_one({"isbn": isbn})
            if sonuc.deleted_count == 0:
                return False, "Silinecek kitap bulunamadı!"
            return True, "Kitap başarıyla silindi!"
        except Exception as e:
            return False, f"Silme hatası: {e}"

    def varsayilan_kayitlari_ekle(self):
        """Koleksiyonlar boşsa test için örnek görevli, kullanıcı ve kitaplar ekler."""
        if self.kullanicilar.count_documents({}) == 0:
            self.kullanicilar.insert_many([
                {
                    "ad_soyad": "Sistem Yöneticisi",
                    "kullanici_adi": "admin",
                    "eposta": "admin@kutuphane.com",
                    "sifre": "1234",
                    "rol": "Görevli",
                    "puan": 80,
                    "cezali_gun": 0
                },
                {
                    "ad_soyad": "Örnek Öğrenci",
                    "kullanici_adi": "ogrenci1",
                    "eposta": "ogrenci@kutuphane.com",
                    "sifre": "1234",
                    "rol": "Kullanıcı",
                    "puan": 80,
                    "cezali_gun": 0
                }
            ])

        if self.kitaplar.count_documents({}) == 0:
            self.kitaplar.insert_many([
                {
                    "isbn": "9789750719387",
                    "kitap_adi": "Suç ve Ceza",
                    "yazar": "Fyodor Dostoyevski",
                    "kategori": "Roman",
                    "raf_kodu": "A-12",
                    "stok": 5
                },
                {
                    "isbn": "9789750726439",
                    "kitap_adi": "1984",
                    "yazar": "George Orwell",
                    "kategori": "Bilim Kurgu",
                    "raf_kodu": "B-04",
                    "stok": 3
                }
            ])

    def kayit_ekle(self, ad_soyad, kullanici_adi, eposta, sifre, rol):
        if self.kullanicilar.find_one({"kullanici_adi": kullanici_adi}):
            return False, "Bu kullanıcı adı / görevli no zaten kayıtlı!"

        self.kullanicilar.insert_one({
            "ad_soyad": ad_soyad,
            "kullanici_adi": kullanici_adi,
            "eposta": eposta,
            "sifre": sifre,
            "rol": rol,
            "puan": 80,
            "cezali_gun": 0
        })
        return True, "Kayıt başarıyla oluşturuldu!"

    def giris_dogrula(self, kullanici_adi, sifre, rol):
        kayit = self.kullanicilar.find_one({
            "kullanici_adi": kullanici_adi,
            "sifre": sifre,
            "rol": rol
        })
        if kayit:
            return (kayit["ad_soyad"], kayit.get("puan", 80), kayit.get("cezali_gun", 0))
        return None

    def sifre_guncelle(self, kullanici_adi, eposta, yeni_sifre, rol):
        sonuc = self.kullanicilar.update_one(
            {"kullanici_adi": kullanici_adi, "eposta": eposta, "rol": rol},
            {"$set": {"sifre": yeni_sifre}}
        )
        return sonuc.modified_count > 0

    def kullanici_bilgi_getir(self, kullanici_adi):
        return self.kullanicilar.find_one({"kullanici_adi": kullanici_adi}, {"_id": 0})

    def kitap_ekle(self, isbn, kitap_adi, yazar, kategori, raf_kodu, stok):
        if self.kitaplar.find_one({"isbn": isbn}):
            return False, "Bu ISBN numarasına sahip bir kitap zaten kayıtlı!"

        self.kitaplar.insert_one({
            "isbn": isbn,
            "kitap_adi": kitap_adi,
            "yazar": yazar,
            "kategori": kategori,
            "raf_kodu": raf_kodu,
            "stok": int(stok)
        })
        return True, "Kitap başarıyla veritabanına eklendi!"

    def kitaplari_getir(self):
        return list(self.kitaplar.find({}, {"_id": 0}))

    def odunc_ver(self, kullanici_adi, isbn, gun_suresi=15):
        kullanici = self.kullanicilar.find_one({"kullanici_adi": kullanici_adi, "rol": "Kullanıcı"})
        if not kullanici:
            return False, "Bu kullanıcı adına sahip bir üye bulunamadı!"

        aktif_sayisi = self.odunc_islemleri.count_documents({
            "kullanici_adi": kullanici_adi,
            "durum": "Aktif"
        })
        if aktif_sayisi >= 3:
            return False, f"{kullanici_adi} kullanıcısı maksimum 3 kitap limitine ulaştı! Elindeki kitaplardan birini iade etmeden yenisini alamaz."

        kitap = self.kitaplar.find_one({"isbn": isbn})
        if not kitap:
            return False, "Bu ISBN numarasına sahip bir kitap bulunamadı!"
        if kitap.get("stok", 0) <= 0:
            return False, "Bu kitabın stoğu tükenmiş!"

        alis_tarihi = datetime.now()
        son_teslim = alis_tarihi + timedelta(days=gun_suresi)

        self.odunc_islemleri.insert_one({
            "kullanici_adi": kullanici_adi,
            "isbn": isbn,
            "kitap_adi": kitap["kitap_adi"],
            "alis_tarihi": alis_tarihi.strftime("%d.%m.%Y"),
            "son_teslim_tarihi": son_teslim.strftime("%d.%m.%Y"),
            "teslim_tarihi": "-",
            "durum": "Aktif"
        })

        self.kitaplar.update_one({"isbn": isbn}, {"$inc": {"stok": -1}})
        return True, f"'{kitap['kitap_adi']}' kitabı {kullanici_adi} kullanıcısına ödünç verildi!"

    def iade_al(self, kullanici_adi, kitap_adi, alis_tarihi_str):
        """Seçilen aktif ödünç kaydını iade alır, stoğu artırır, ödül/ceza puanını hesaplar."""
        kayit = self.odunc_islemleri.find_one({
            "kullanici_adi": kullanici_adi,
            "kitap_adi": kitap_adi,
            "alis_tarihi": alis_tarihi_str,
            "durum": "Aktif"
        })
        if not kayit:
            return False, "Aktif ödünç kaydı bulunamadı!"

        bugun = datetime.now()
        son_teslim = datetime.strptime(kayit["son_teslim_tarihi"], "%d.%m.%Y")

        geciken_gun = (bugun.date() - son_teslim.date()).days

        kullanici = self.kullanicilar.find_one({"kullanici_adi": kullanici_adi})
        mevcut_puan = kullanici.get("puan", 80) if kullanici else 80
        mevcut_ceza = kullanici.get("cezali_gun", 0) if kullanici else 0

        if geciken_gun > 0:
            ceza_puani = geciken_gun * 5
            yeni_puan = max(0, mevcut_puan - ceza_puani)
            yeni_ceza = mevcut_ceza + geciken_gun
            durum_mesaji = f"Kitap {geciken_gun} gün gecikmeli iade edildi (-{ceza_puani} Puan)."
        else:
            yeni_puan = mevcut_puan + 10
            yeni_ceza = mevcut_ceza
            durum_mesaji = "Kitap zamanında iade edildi (+10 Puan ödül kazanıldı!)."

        self.odunc_islemleri.update_one(
            {"_id": kayit["_id"]},
            {
                "$set": {
                    "durum": "İade Edildi",
                    "teslim_tarihi": bugun.strftime("%d.%m.%Y")
                }
            }
        )

        self.kitaplar.update_one({"isbn": kayit["isbn"]}, {"$inc": {"stok": 1}})

        self.kullanicilar.update_one(
            {"kullanici_adi": kullanici_adi},
            {"$set": {"puan": yeni_puan, "cezali_gun": yeni_ceza}}
        )

        return True, f"'{kitap_adi}' iade alındı.\n{durum_mesaji}\nGüncel Puan: {yeni_puan}"

    def aktif_oduncleri_getir(self):
        return list(self.odunc_islemleri.find({"durum": "Aktif"}, {"_id": 0}))

    def kullanici_odunclerini_getir(self, kullanici_adi):
        return list(self.odunc_islemleri.find(
            {"kullanici_adi": kullanici_adi, "durum": "Aktif"},
            {"_id": 0}
        ))

    def kullanici_okuma_gecmisi_getir(self, kullanici_adi):
        return list(self.odunc_islemleri.find(
            {"kullanici_adi": kullanici_adi, "durum": "İade Edildi"},
            {"_id": 0}
        ))