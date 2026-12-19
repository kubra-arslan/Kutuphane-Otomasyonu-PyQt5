import sys
from PyQt5 import QtWidgets
from ui_giris import Ui_MainWindow as Ui_Giris
from ui_kayit import Ui_MainWindow as Ui_Kayit
from ui_gorevli_paneli import Ui_MainWindow as Ui_Gorevli
from ui_kullanıcı_kişisel_takip_paneli import Ui_MainWindow as Ui_Kullanici
from database import Veritabani


class SifreSifirlamaPenceresi(QtWidgets.QDialog):
    def __init__(self, rol, db, parent=None):
        super().__init__(parent)
        self.rol = rol
        self.db = db
        self.setWindowTitle(f"Kütüphane Otomasyonu - Şifre Sıfırlama ({rol})")
        self.setFixedSize(330, 240)

        layout = QtWidgets.QVBoxLayout(self)

        etiket = "Görevli No:" if rol == "Görevli" else "Kullanıcı Adı:"
        layout.addWidget(QtWidgets.QLabel(etiket))
        self.txt_kimlik = QtWidgets.QLineEdit()
        layout.addWidget(self.txt_kimlik)

        layout.addWidget(QtWidgets.QLabel("Kayıtlı E-posta Adresi:"))
        self.txt_eposta = QtWidgets.QLineEdit()
        layout.addWidget(self.txt_eposta)

        layout.addWidget(QtWidgets.QLabel("Yeni Şifre:"))
        self.txt_yeni_sifre = QtWidgets.QLineEdit()
        self.txt_yeni_sifre.setEchoMode(QtWidgets.QLineEdit.Password)
        layout.addWidget(self.txt_yeni_sifre)

        self.btn_guncelle = QtWidgets.QPushButton("Şifreyi Güncelle")
        self.btn_guncelle.clicked.connect(self.sifreyi_guncelle)
        layout.addWidget(self.btn_guncelle)

    def sifreyi_guncelle(self):
        kimlik = self.txt_kimlik.text().strip()
        eposta = self.txt_eposta.text().strip()
        yeni_sifre = self.txt_yeni_sifre.text().strip()

        if not kimlik or not eposta or not yeni_sifre:
            QtWidgets.QMessageBox.warning(self, "Eksik Bilgi", "Lütfen tüm alanları doldurun!")
            return

        basarili = self.db.sifre_guncelle(kimlik, eposta, yeni_sifre, self.rol)
        if basarili:
            QtWidgets.QMessageBox.information(
                self,
                "Başarılı",
                f"Sayın {kimlik}, şifreniz güncellendi! Yeni şifrenizle giriş yapabilirsiniz."
            )
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(
                self,
                "Hata",
                "Girilen bilgilerle eşleşen bir kayıt bulunamadı! Lütfen bilgileri kontrol edin."
            )


class KayitPenceresi(QtWidgets.QMainWindow, Ui_Kayit):
    def __init__(self, giris_penceresi, db):
        super().__init__()
        self.setupUi(self)
        self.setFixedSize(800, 540)
        self.giris_penceresi = giris_penceresi
        self.db = db

        self.btn_giris_don.clicked.connect(self.girise_don)
        self.btn_kayit_tamamla.clicked.connect(self.kayit_kontrol)

    def girise_don(self):
        self.close()
        self.giris_penceresi.show()

    def kayit_kontrol(self):
        ad_soyad = self.txt_ad_soyad.text().strip()
        kullanici_adi = self.txt_kullanici_adi.text().strip()
        eposta = self.txt_eposta.text().strip()
        sifre = self.txt_sifre.text().strip()
        sifre_tekrar = self.txt_sifre_tekrar.text().strip()
        rol = self.cmb_rol.currentText()

        if not all([ad_soyad, kullanici_adi, eposta, sifre, sifre_tekrar]):
            QtWidgets.QMessageBox.warning(self, "Eksik Bilgi", "Lütfen tüm alanları doldurun!")
            return

        if sifre != sifre_tekrar:
            QtWidgets.QMessageBox.warning(self, "Hata", "Girdiğiniz şifreler birbiriyle eşleşmiyor!")
            return

        basarili, mesaj = self.db.kayit_ekle(ad_soyad, kullanici_adi, eposta, sifre, rol)
        if basarili:
            QtWidgets.QMessageBox.information(
                self,
                "Kayıt Başarılı",
                f"Sayın {ad_soyad}, '{rol}' olarak kaydınız başarıyla oluşturuldu!"
            )
            self.txt_ad_soyad.clear()
            self.txt_kullanici_adi.clear()
            self.txt_eposta.clear()
            self.txt_sifre.clear()
            self.txt_sifre_tekrar.clear()
            self.girise_don()
        else:
            QtWidgets.QMessageBox.warning(self, "Kayıt Hatası", mesaj)


class GorevliPenceresi(QtWidgets.QMainWindow, Ui_Gorevli):
    def __init__(self, giris_penceresi, db):
        super().__init__()
        self.setupUi(self)
        self.setFixedSize(800, 540)
        self.giris_penceresi = giris_penceresi
        self.db = db

        self.btn_cikis_yap.clicked.connect(self.cikis_yap)
        self.btn_yeni_ekle.clicked.connect(self.kitap_kaydet)
        self.btn_guncelle.clicked.connect(self.kitap_guncelle_islem)
        self.btn_sil.clicked.connect(self.kitap_sil_islem)
        self.btn_odunc_ver.clicked.connect(self.odunc_ver_islem)
        self.btn_iade_puan_guncelle.clicked.connect(self.iade_al_islem)

        # Arama kutusuna yazdıkça kitaplar tablosunu anlık filtrele
        self.txt_kitap_ara.textChanged.connect(self.kitap_ara)

        # Kitaplar tablosundan bir satıra tıklanınca kutuları otomatik doldur
        self.tbl_kitaplar.cellClicked.connect(self.secili_kitap_bilgisi_doldur)

        # Aktif ödünç tablosundan bir satır seçildiğinde alttaki üye durum bilgisini ve akıllı öneriyi güncelle
        self.tbl_aktif_odunc.cellClicked.connect(self.secili_uye_bilgisi_goster)

        self.kitaplari_listele()
        self.aktif_oduncleri_listele()

    def kitap_ara(self):
        aranan = self.txt_kitap_ara.text().strip().lower()
        for satir in range(self.tbl_kitaplar.rowCount()):
            eslesme = False
            for sutun in range(self.tbl_kitaplar.columnCount()):
                item = self.tbl_kitaplar.item(satir, sutun)
                if item and aranan in item.text().lower():
                    eslesme = True
                    break
            self.tbl_kitaplar.setRowHidden(satir, not eslesme)

    def rozet_hesapla(self, puan):
        if puan >= 200:
            return "Usta Okuyucu"
        elif puan >= 150:
            return "Kitap Kurdu"
        elif puan >= 80:
            return "Yeni Okur"
        else:
            return "Dikkatli Okur"

    def secili_uye_bilgisi_goster(self, row, column):
        kullanici_item = self.tbl_aktif_odunc.item(row, 0)
        if not kullanici_item:
            return
        kullanici_adi = kullanici_item.text()
        bilgi = self.db.kullanici_bilgi_getir(kullanici_adi)
        if bilgi:
            puan = bilgi.get("puan", 80)
            ceza = bilgi.get("cezali_gun", 0)
            rozet = self.rozet_hesapla(puan)
            self.lbl_uye_durum_bilgi.setText(
                f"Kullanıcı: {kullanici_adi} | Puan: {puan} | Rozet: {rozet} | Cezalı Gün Sayısı: {ceza}"
            )

        self.gorevli_akilli_oneri_guncelle(kullanici_adi)

    def gorevli_akilli_oneri_guncelle(self, kullanici_adi):
        tum_kitaplar = self.db.kitaplari_getir()
        if not tum_kitaplar:
            self.lbl_akilli_oneri.setText("Akıllı Öneri: Kütüphanede henüz kitap yok.")
            return

        gecmis_kitaplar = self.db.kullanici_okuma_gecmisi_getir(kullanici_adi)
        aktif_kitaplar = self.db.kullanici_odunclerini_getir(kullanici_adi)

        okunan_veya_aktif = {
            str(k.get("kitap_adi", "")) for k in (gecmis_kitaplar + aktif_kitaplar)
        }

        kategori_sayisi = {}
        kitap_kategori_haritasi = {
            str(k.get("kitap_adi", "")): str(k.get("kategori", "")) for k in tum_kitaplar
        }

        for k in gecmis_kitaplar:
            kat = kitap_kategori_haritasi.get(str(k.get("kitap_adi", "")), "")
            if kat:
                kategori_sayisi[kat] = kategori_sayisi.get(kat, 0) + 1

        oneri = None
        if kategori_sayisi:
            favori_kategori = max(kategori_sayisi, key=kategori_sayisi.get)
            for k in tum_kitaplar:
                if (
                    str(k.get("kategori", "")) == favori_kategori
                    and str(k.get("kitap_adi", "")) not in okunan_veya_aktif
                    and int(k.get("stok", 0)) > 0
                ):
                    oneri = f"'{k.get('kitap_adi')}' ({favori_kategori} kategorisini sevdiği için)"
                    break

        if not oneri:
            for k in tum_kitaplar:
                if str(k.get("kitap_adi", "")) not in okunan_veya_aktif and int(k.get("stok", 0)) > 0:
                    oneri = f"'{k.get('kitap_adi')}' - {k.get('yazar', '')}"
                    break

        if oneri:
            self.lbl_akilli_oneri.setText(f"Akıllı Öneri: {oneri}")
        else:
            self.lbl_akilli_oneri.setText("Akıllı Öneri: Bu kullanıcı tüm kitapları okumuş.")

    def kitaplari_listele(self):
        kitaplar = self.db.kitaplari_getir()
        self.tbl_kitaplar.setRowCount(0)

        for satir_indeks, kitap in enumerate(kitaplar):
            self.tbl_kitaplar.insertRow(satir_indeks)
            self.tbl_kitaplar.setItem(satir_indeks, 0, QtWidgets.QTableWidgetItem(str(kitap.get("isbn", ""))))
            self.tbl_kitaplar.setItem(satir_indeks, 1, QtWidgets.QTableWidgetItem(str(kitap.get("kitap_adi", ""))))
            self.tbl_kitaplar.setItem(satir_indeks, 2, QtWidgets.QTableWidgetItem(str(kitap.get("yazar", ""))))
            self.tbl_kitaplar.setItem(satir_indeks, 3, QtWidgets.QTableWidgetItem(str(kitap.get("raf_kodu", ""))))
            self.tbl_kitaplar.setItem(satir_indeks, 4, QtWidgets.QTableWidgetItem(str(kitap.get("stok", ""))))

        if self.txt_kitap_ara.text().strip():
            self.kitap_ara()

    def secili_kitap_bilgisi_doldur(self, row, column):
        isbn = self.tbl_kitaplar.item(row, 0).text() if self.tbl_kitaplar.item(row, 0) else ""
        kitap_adi = self.tbl_kitaplar.item(row, 1).text() if self.tbl_kitaplar.item(row, 1) else ""
        yazar = self.tbl_kitaplar.item(row, 2).text() if self.tbl_kitaplar.item(row, 2) else ""
        raf_kodu = self.tbl_kitaplar.item(row, 3).text() if self.tbl_kitaplar.item(row, 3) else ""
        stok = self.tbl_kitaplar.item(row, 4).text() if self.tbl_kitaplar.item(row, 4) else ""

        self.txt_isbn.setText(isbn)
        self.txt_kitap_adi.setText(kitap_adi)
        self.txt_yazar.setText(yazar)
        self.txt_raf_kodu.setText(raf_kodu)
        self.txt_stok_adedi.setText(stok)

        for kitap in self.db.kitaplari_getir():
            if str(kitap.get("isbn", "")) == isbn:
                self.txt_kategori.setText(str(kitap.get("kategori", "")))
                break

    def kitap_kaydet(self):
        isbn = self.txt_isbn.text().strip()
        kitap_adi = self.txt_kitap_adi.text().strip()
        yazar = self.txt_yazar.text().strip()
        kategori = self.txt_kategori.text().strip()
        raf_kodu = self.txt_raf_kodu.text().strip()
        stok = self.txt_stok_adedi.text().strip()

        if not all([isbn, kitap_adi, yazar, kategori, raf_kodu, stok]):
            QtWidgets.QMessageBox.warning(self, "Eksik Bilgi", "Lütfen tüm kitap alanlarını doldurun!")
            return

        if not stok.isdigit():
            QtWidgets.QMessageBox.warning(self, "Hata", "Stok adedi sadece sayı olmalıdır!")
            return

        basarili, mesaj = self.db.kitap_ekle(isbn, kitap_adi, yazar, kategori, raf_kodu, stok)
        if basarili:
            QtWidgets.QMessageBox.information(self, "Başarılı", mesaj)
            self.txt_isbn.clear()
            self.txt_kitap_adi.clear()
            self.txt_yazar.clear()
            self.txt_kategori.clear()
            self.txt_raf_kodu.clear()
            self.txt_stok_adedi.clear()
            self.kitaplari_listele()
        else:
            QtWidgets.QMessageBox.warning(self, "Kayıt Hatası", mesaj)

    def kitap_guncelle_islem(self):
        isbn = self.txt_isbn.text().strip()
        kitap_adi = self.txt_kitap_adi.text().strip()
        yazar = self.txt_yazar.text().strip()
        kategori = self.txt_kategori.text().strip()
        raf_kodu = self.txt_raf_kodu.text().strip()
        stok = self.txt_stok_adedi.text().strip()

        if not all([isbn, kitap_adi, yazar, kategori, raf_kodu, stok]):
            QtWidgets.QMessageBox.warning(self, "Eksik Bilgi", "Lütfen güncellenecek tüm alanları doldurun!")
            return

        if not stok.isdigit():
            QtWidgets.QMessageBox.warning(self, "Hata", "Stok adedi sadece sayı olmalıdır!")
            return

        basarili, mesaj = self.db.kitap_guncelle(isbn, kitap_adi, yazar, kategori, raf_kodu, stok)
        if basarili:
            QtWidgets.QMessageBox.information(self, "Başarılı", mesaj)
            self.kitaplari_listele()
        else:
            QtWidgets.QMessageBox.warning(self, "Güncelleme Hatası", mesaj)

    def kitap_sil_islem(self):
        secili_satir = self.tbl_kitaplar.currentRow()
        if secili_satir < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Seçim Yapılmadı",
                "Lütfen tablodan silmek istediğiniz kitabı seçin!"
            )
            return

        isbn = self.tbl_kitaplar.item(secili_satir, 0).text()
        kitap_adi = self.tbl_kitaplar.item(secili_satir, 1).text()

        onay = QtWidgets.QMessageBox.question(
            self,
            "Kitap Sil",
            f"'{kitap_adi}' (ISBN: {isbn}) kitabını silmek istediğinize emin misiniz?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )

        if onay == QtWidgets.QMessageBox.Yes:
            basarili, mesaj = self.db.kitap_sil(isbn)
            if basarili:
                QtWidgets.QMessageBox.information(self, "Silindi", mesaj)
                self.txt_isbn.clear()
                self.txt_kitap_adi.clear()
                self.txt_yazar.clear()
                self.txt_kategori.clear()
                self.txt_raf_kodu.clear()
                self.txt_stok_adedi.clear()
                self.kitaplari_listele()
            else:
                QtWidgets.QMessageBox.warning(self, "Silme Hatası", mesaj)

    def aktif_oduncleri_listele(self):
        oduncler = self.db.aktif_oduncleri_getir()
        self.tbl_aktif_odunc.setRowCount(0)

        for satir_indeks, kayit in enumerate(oduncler):
            self.tbl_aktif_odunc.insertRow(satir_indeks)
            self.tbl_aktif_odunc.setItem(satir_indeks, 0, QtWidgets.QTableWidgetItem(str(kayit.get("kullanici_adi", ""))))
            self.tbl_aktif_odunc.setItem(satir_indeks, 1, QtWidgets.QTableWidgetItem(str(kayit.get("kitap_adi", ""))))
            self.tbl_aktif_odunc.setItem(satir_indeks, 2, QtWidgets.QTableWidgetItem(str(kayit.get("alis_tarihi", ""))))
            self.tbl_aktif_odunc.setItem(satir_indeks, 3, QtWidgets.QTableWidgetItem(str(kayit.get("son_teslim_tarihi", ""))))
            self.tbl_aktif_odunc.setItem(satir_indeks, 4, QtWidgets.QTableWidgetItem(str(kayit.get("durum", ""))))

    def odunc_ver_islem(self):
        kullanici_adi = self.txt_odunc_kullanici_adi.text().strip()
        isbn = self.txt_odunc_isbn.text().strip()

        if not kullanici_adi or not isbn:
            QtWidgets.QMessageBox.warning(self, "Eksik Bilgi", "Lütfen kullanıcı adı ve ISBN alanlarını doldurun!")
            return

        basarili, mesaj = self.db.odunc_ver(kullanici_adi, isbn)
        if basarili:
            QtWidgets.QMessageBox.information(self, "Başarılı", mesaj)
            self.txt_odunc_kullanici_adi.clear()
            self.txt_odunc_isbn.clear()
            self.kitaplari_listele()
            self.aktif_oduncleri_listele()
        else:
            QtWidgets.QMessageBox.warning(self, "Hata", mesaj)

    def iade_al_islem(self):
        secili_satir = self.tbl_aktif_odunc.currentRow()
        if secili_satir < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Seçim Yapılmadı",
                "Lütfen yukarıdaki 'Aktif Ödünç Listesi' tablosundan iade alınacak satırı seçin!"
            )
            return

        kullanici_adi = self.tbl_aktif_odunc.item(secili_satir, 0).text()
        kitap_adi = self.tbl_aktif_odunc.item(secili_satir, 1).text()
        alis_tarihi = self.tbl_aktif_odunc.item(secili_satir, 2).text()

        basarili, mesaj = self.db.iade_al(kullanici_adi, kitap_adi, alis_tarihi)
        if basarili:
            QtWidgets.QMessageBox.information(self, "İade Tamamlandı", mesaj)
            self.kitaplari_listele()
            self.aktif_oduncleri_listele()

            bilgi = self.db.kullanici_bilgi_getir(kullanici_adi)
            if bilgi:
                puan = bilgi.get("puan", 80)
                ceza = bilgi.get("cezali_gun", 0)
                rozet = self.rozet_hesapla(puan)
                self.lbl_uye_durum_bilgi.setText(
                    f"Kullanıcı: {kullanici_adi} | Puan: {puan} | Rozet: {rozet} | Cezalı Gün Sayısı: {ceza}"
                )
            self.gorevli_akilli_oneri_guncelle(kullanici_adi)
        else:
            QtWidgets.QMessageBox.warning(self, "Hata", mesaj)

    def cikis_yap(self):
        onay = QtWidgets.QMessageBox.question(
            self,
            "Çıkış",
            "Görevli panelinden çıkmak istiyor musun?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )
        if onay == QtWidgets.QMessageBox.Yes:
            self.close()
            self.giris_penceresi.show()


class KullaniciPenceresi(QtWidgets.QMainWindow, Ui_Kullanici):
    def __init__(self, giris_penceresi, db):
        super().__init__()
        self.setupUi(self)
        self.setFixedSize(800, 540)
        self.giris_penceresi = giris_penceresi
        self.db = db

        self.btn_guvenli_cikis.clicked.connect(self.cikis_yap)

    def rozet_hesapla(self, puan):
        if puan >= 200:
            return "Usta Okuyucu"
        elif puan >= 150:
            return "Kitap Kurdu"
        elif puan >= 80:
            return "Yeni Okur"
        else:
            return "Dikkatli Okur"

    def paneli_guncelle(self, kullanici_adi):
        kullanici_bilgi = self.db.kullanici_bilgi_getir(kullanici_adi)
        ad_soyad = kullanici_bilgi.get("ad_soyad", "") if kullanici_bilgi else ""
        puan = kullanici_bilgi.get("puan", 80) if kullanici_bilgi else 80
        rozet = self.rozet_hesapla(puan)

        self.lbl_hosgeldin.setText(f"Hoş Geldin, {ad_soyad} | Kullanıcı Adı: {kullanici_adi}")
        self.lbl_puan_rozet.setText(f"Puan: {puan} | Rozet: {rozet}")

        aktif_kitaplar = self.db.kullanici_odunclerini_getir(kullanici_adi)
        self.tbl_aktif_kitaplar.setRowCount(0)

        for satir_indeks, kayit in enumerate(aktif_kitaplar):
            self.tbl_aktif_kitaplar.insertRow(satir_indeks)
            self.tbl_aktif_kitaplar.setItem(satir_indeks, 0, QtWidgets.QTableWidgetItem(str(kayit.get("kitap_adi", ""))))
            self.tbl_aktif_kitaplar.setItem(satir_indeks, 1, QtWidgets.QTableWidgetItem(str(kayit.get("alis_tarihi", ""))))
            self.tbl_aktif_kitaplar.setItem(satir_indeks, 2, QtWidgets.QTableWidgetItem(str(kayit.get("son_teslim_tarihi", ""))))

        bos_stil = "background-color: #ecf0f1; border: 1px solid #bdc3c7; border-radius: 4px;"
        yesil_stil = "background-color: #2ecc71; border: 1px solid #27ae60; border-radius: 4px;"
        sari_stil = "background-color: #f1c40f; border: 1px solid #f39c12; border-radius: 4px;"
        kirmizi_stil = "background-color: #e74c3c; border: 1px solid #c0392b; border-radius: 4px;"

        kitap_sayisi = len(aktif_kitaplar)

        self.lbl_hak_1.setStyleSheet(yesil_stil if kitap_sayisi >= 1 else bos_stil)
        self.lbl_hak_2.setStyleSheet(sari_stil if kitap_sayisi >= 2 else bos_stil)
        self.lbl_hak_3.setStyleSheet(kirmizi_stil if kitap_sayisi >= 3 else bos_stil)

        gecmis_kitaplar = self.db.kullanici_okuma_gecmisi_getir(kullanici_adi)
        self.tbl_okuma_gecmisi.setRowCount(0)

        for satir_indeks, kayit in enumerate(gecmis_kitaplar):
            self.tbl_okuma_gecmisi.insertRow(satir_indeks)
            self.tbl_okuma_gecmisi.setItem(satir_indeks, 0, QtWidgets.QTableWidgetItem(str(kayit.get("kitap_adi", ""))))
            self.tbl_okuma_gecmisi.setItem(satir_indeks, 1, QtWidgets.QTableWidgetItem(str(kayit.get("alis_tarihi", ""))))
            self.tbl_okuma_gecmisi.setItem(satir_indeks, 2, QtWidgets.QTableWidgetItem(str(kayit.get("teslim_tarihi", ""))))

    def cikis_yap(self):
        onay = QtWidgets.QMessageBox.question(
            self,
            "Güvenli Çıkış",
            "Oturumu kapatıp giriş ekranına dönmek istiyor musun?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )
        if onay == QtWidgets.QMessageBox.Yes:
            self.close()
            self.giris_penceresi.show()


class GirisPenceresi(QtWidgets.QMainWindow, Ui_Giris):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setFixedSize(800, 540)

        self.db = Veritabani()

        self.kayit_penceresi = KayitPenceresi(self, self.db)
        self.gorevli_penceresi = GorevliPenceresi(self, self.db)
        self.kullanici_penceresi = KullaniciPenceresi(self, self.db)

        self.btn_gorevli_giris.clicked.connect(self.gorevli_giris_kontrol)
        self.btn_ogrenci_giris.clicked.connect(self.kullanici_giris_kontrol)

        self.btn_gorevli_kayit.clicked.connect(lambda: self.kayit_ekranini_ac("Görevli"))
        self.btn_kayit_ol.clicked.connect(lambda: self.kayit_ekranini_ac("Kullanıcı"))

        self.btn_sifremi_unuttum.clicked.connect(lambda: self.sifre_sifirlama_ac("Görevli"))
        self.btn_ogrenci_sifremi_unutum.clicked.connect(lambda: self.sifre_sifirlama_ac("Kullanıcı"))

    def kayit_ekranini_ac(self, varsayilan_rol):
        self.kayit_penceresi.cmb_rol.setCurrentText(varsayilan_rol)
        self.hide()
        self.kayit_penceresi.show()

    def sifre_sifirlama_ac(self, rol):
        pencere = SifreSifirlamaPenceresi(rol, self.db, self)
        pencere.exec_()

    def gorevli_giris_kontrol(self):
        gorevli_no = self.txt_gorevli_no.text().strip()
        sifre = self.txt_gorevli_sifre.text().strip()

        if not gorevli_no or not sifre:
            self.lbl_hata.setStyleSheet("color: red; font-weight: bold;")
            self.lbl_hata.setText("Lütfen görevli no ve şifre alanlarını doldurunuz!")
            return

        kullanici_bilgi = self.db.giris_dogrula(gorevli_no, sifre, "Görevli")
        if kullanici_bilgi:
            self.lbl_hata.setText("")
            self.txt_gorevli_sifre.clear()
            self.hide()
            self.gorevli_penceresi.show()
        else:
            self.lbl_hata.setStyleSheet("color: red; font-weight: bold;")
            self.lbl_hata.setText("Hatalı görevli no veya şifre!")

    def kullanici_giris_kontrol(self):
        kullanici = self.txt_kullanici_adi.text().strip()
        sifre = self.txt_ogrenci_sifre.text().strip()

        if not kullanici or not sifre:
            self.lbl_hata_2.setStyleSheet("color: red; font-weight: bold;")
            self.lbl_hata_2.setText("Lütfen kullanıcı adı ve şifre alanlarını doldurunuz!")
            return

        kullanici_bilgi = self.db.giris_dogrula(kullanici, sifre, "Kullanıcı")
        if kullanici_bilgi:
            self.lbl_hata_2.setText("")
            self.txt_ogrenci_sifre.clear()
            self.kullanici_penceresi.paneli_guncelle(kullanici)
            self.hide()
            self.kullanici_penceresi.show()
        else:
            self.lbl_hata_2.setStyleSheet("color: red; font-weight: bold;")
            self.lbl_hata_2.setText("Hatalı kullanıcı adı veya şifre!")


STIL_QSS = """
QMainWindow, QDialog {
    background-color: #f8f4f5;
}
QLabel {
    color: #3b1c26;
    font-size: 13px;
}
QFrame#frame {
    background-color: #ffffff;
    border: 1px solid #dfd0d4;
    border-radius: 8px;
}
QLineEdit {
    background-color: #ffffff;
    border: 1px solid #d5c2c7;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 13px;
    color: #2b141c;
}
QLineEdit:focus {
    border: 1.5px solid #8c2447;
}
QPushButton {
    background-color: #6d1a36;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 7px 14px;
    font-size: 13px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #8c2447;
}
QPushButton:pressed {
    background-color: #4a1024;
}
QPushButton[flat="true"] {
    background-color: transparent;
    color: #8c2447;
    font-weight: normal;
}
QPushButton[flat="true"]:hover {
    text-decoration: underline;
    background-color: transparent;
}
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #fcf9fa;
    border: 1px solid #d5c2c7;
    border-radius: 6px;
    gridline-color: #eadce0;
    selection-background-color: #a33b5c;
    selection-color: #ffffff;
}
QHeaderView::section {
    background-color: #6d1a36;
    color: #ffffff;
    padding: 6px;
    border: none;
    font-weight: bold;
}
QTabWidget::pane {
    border: 1px solid #d5c2c7;
    background-color: #ffffff;
    border-radius: 6px;
}
QTabBar::tab {
    background-color: #eadce0;
    color: #3b1c26;
    padding: 7px 14px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background-color: #6d1a36;
    color: #ffffff;
    font-weight: bold;
}
"""


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(STIL_QSS)
    pencere = GirisPenceresi()
    pencere.show()
    sys.exit(app.exec_())