import sys
from PyQt5 import QtWidgets
from ui_giris import Ui_MainWindow as Ui_Giris
from ui_kayit import Ui_MainWindow as Ui_Kayit


class KayitPenceresi(QtWidgets.QMainWindow, Ui_Kayit):
    def __init__(self, giris_penceresi):
        super().__init__()
        self.setupUi(self)
        self.giris_penceresi = giris_penceresi

        # Buton bağlantıları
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


class GirisPenceresi(QtWidgets.QMainWindow, Ui_Giris):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.kayit_penceresi = KayitPenceresi(self)

        # Giriş butonları
        self.btn_gorevli_giris.clicked.connect(self.gorevli_giris_kontrol)
        self.btn_ogrenci_giris.clicked.connect(self.kullanici_giris_kontrol)

        # Kayıt Ol butonları
        self.btn_gorevli_kayit.clicked.connect(lambda: self.kayit_ekranini_ac("Görevli"))
        self.btn_kayit_ol.clicked.connect(lambda: self.kayit_ekranini_ac("Kullanıcı"))

    def kayit_ekranini_ac(self, varsayilan_rol):
        self.kayit_penceresi.cmb_rol.setCurrentText(varsayilan_rol)
        self.hide()
        self.kayit_penceresi.show()

    def gorevli_giris_kontrol(self):
        gorevli_no = self.txt_gorevli_no.text().strip()
        sifre = self.txt_gorevli_sifre.text().strip()

        if not gorevli_no or not sifre:
            self.lbl_hata.setStyleSheet("color: red; font-weight: bold;")
            self.lbl_hata.setText("Lütfen görevli no ve şifre alanlarını doldurunuz!")
        else:
            self.lbl_hata.setStyleSheet("color: green; font-weight: bold;")
            self.lbl_hata.setText(f"Hoş Geldiniz Görevli: {gorevli_no}")

    def kullanici_giris_kontrol(self):
        kullanici = self.txt_kullanici_adi.text().strip()
        sifre = self.txt_ogrenci_sifre.text().strip()

        if not kullanici or not sifre:
            self.lbl_hata_2.setStyleSheet("color: red; font-weight: bold;")
            self.lbl_hata_2.setText("Lütfen kullanıcı adı ve şifre alanlarını doldurunuz!")
        else:
            self.lbl_hata_2.setStyleSheet("color: green; font-weight: bold;")
            self.lbl_hata_2.setText(f"Hoş Geldiniz, {kullanici}")


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    pencere = GirisPenceresi()
    pencere.show()
    sys.exit(app.exec_())