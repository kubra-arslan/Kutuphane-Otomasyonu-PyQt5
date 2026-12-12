import sys
from PyQt5 import QtWidgets
from ui_giris import Ui_MainWindow as Ui_Giris
from ui_kayit import Ui_MainWindow as Ui_Kayit
from ui_gorevli_paneli import Ui_MainWindow as Ui_Gorevli
from ui_kullanıcı_kişisel_takip_paneli import Ui_MainWindow as Ui_Kullanici


class SifreSifirlamaPenceresi(QtWidgets.QDialog):
    def __init__(self, rol, parent=None):
        super().__init__(parent)
        self.rol = rol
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

        # Veritabanı (SQLite) eklendiğinde burada e-posta ve kullanıcı kontrolü ile UPDATE yapılacak
        QtWidgets.QMessageBox.information(
            self,
            "Başarılı",
            f"Sayın {kimlik}, şifreniz başarıyla güncellendi! Yeni şifrenizle giriş yapabilirsiniz."
        )
        self.accept()


class KayitPenceresi(QtWidgets.QMainWindow, Ui_Kayit):
    def __init__(self, giris_penceresi):
        super().__init__()
        self.setupUi(self)
        self.setFixedSize(self.size())
        self.giris_penceresi = giris_penceresi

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

        QtWidgets.QMessageBox.information(
            self,
            "Kayıt Başarılı",
            f"Sayın {ad_soyad}, '{rol}' olarak kaydınız başarıyla oluşturuldu!"
        )
        self.girise_don()


class GorevliPenceresi(QtWidgets.QMainWindow, Ui_Gorevli):
    def __init__(self, giris_penceresi):
        super().__init__()
        self.setupUi(self)
        self.setFixedSize(self.size())
        self.giris_penceresi = giris_penceresi

        self.btn_cikis_yap.clicked.connect(self.cikis_yap)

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
    def __init__(self, giris_penceresi):
        super().__init__()
        self.setupUi(self)
        self.setFixedSize(self.size())
        self.giris_penceresi = giris_penceresi

        self.btn_guvenli_cikis.clicked.connect(self.cikis_yap)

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
        self.setFixedSize(self.size())

        self.kayit_penceresi = KayitPenceresi(self)
        self.gorevli_penceresi = GorevliPenceresi(self)
        self.kullanici_penceresi = KullaniciPenceresi(self)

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
        pencere = SifreSifirlamaPenceresi(rol, self)
        pencere.exec_()

    def gorevli_giris_kontrol(self):
        gorevli_no = self.txt_gorevli_no.text().strip()
        sifre = self.txt_gorevli_sifre.text().strip()

        if not gorevli_no or not sifre:
            self.lbl_hata.setStyleSheet("color: red; font-weight: bold;")
            self.lbl_hata.setText("Lütfen görevli no ve şifre alanlarını doldurunuz!")
        else:
            self.lbl_hata.setText("")
            self.txt_gorevli_sifre.clear()
            self.hide()
            self.gorevli_penceresi.show()

    def kullanici_giris_kontrol(self):
        kullanici = self.txt_kullanici_adi.text().strip()
        sifre = self.txt_ogrenci_sifre.text().strip()

        if not kullanici or not sifre:
            self.lbl_hata_2.setStyleSheet("color: red; font-weight: bold;")
            self.lbl_hata_2.setText("Lütfen kullanıcı adı ve şifre alanlarını doldurunuz!")
        else:
            self.lbl_hata_2.setText("")
            self.txt_ogrenci_sifre.clear()
            self.kullanici_penceresi.lbl_hosgeldin.setText(f"Hoş Geldin | Kullanıcı Adı: {kullanici}")
            self.hide()
            self.kullanici_penceresi.show()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    pencere = GirisPenceresi()
    pencere.show()
    sys.exit(app.exec_())