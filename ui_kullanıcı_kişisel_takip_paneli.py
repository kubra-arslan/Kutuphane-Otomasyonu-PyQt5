from PyQt5 import QtCore, QtGui, QtWidgets

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(800, 540)
        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")

        self.verticalLayout = QtWidgets.QVBoxLayout(self.centralwidget)
        self.verticalLayout.setContentsMargins(15, 15, 15, 15)
        self.verticalLayout.setSpacing(10)
        self.verticalLayout.setObjectName("verticalLayout")

        self.lbl_kisisel_takip_paneli = QtWidgets.QLabel(self.centralwidget)
        self.lbl_kisisel_takip_paneli.setObjectName("lbl_kisisel_takip_paneli")
        self.verticalLayout.addWidget(self.lbl_kisisel_takip_paneli)

        self.frame = QtWidgets.QFrame(self.centralwidget)
        self.frame.setFrameShape(QtWidgets.QFrame.Box)
        self.frame.setFrameShadow(QtWidgets.QFrame.Raised)
        self.frame.setObjectName("frame")
        self.gridLayout = QtWidgets.QGridLayout(self.frame)
        self.gridLayout.setObjectName("gridLayout")

        self.lbl_hosgeldin = QtWidgets.QLabel(self.frame)
        self.lbl_hosgeldin.setObjectName("lbl_hosgeldin")
        self.gridLayout.addWidget(self.lbl_hosgeldin, 0, 0, 1, 1)

        self.horizontalLayout_2 = QtWidgets.QHBoxLayout()
        self.horizontalLayout_2.setObjectName("horizontalLayout_2")
        self.lbl_puan_rozet = QtWidgets.QLabel(self.frame)
        self.lbl_puan_rozet.setObjectName("lbl_puan_rozet")
        self.horizontalLayout_2.addWidget(self.lbl_puan_rozet)

        self.horizontalLayout = QtWidgets.QHBoxLayout()
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.lbl_hak_1 = QtWidgets.QLabel(self.frame)
        self.lbl_hak_1.setStyleSheet("background-color: #ecf0f1;\n"
                                     "border: 1px solid #bdc3c7;\n"
                                     "border-radius: 4px;")
        self.lbl_hak_1.setText("")
        self.lbl_hak_1.setObjectName("lbl_hak_1")
        self.horizontalLayout.addWidget(self.lbl_hak_1)

        self.lbl_hak_2 = QtWidgets.QLabel(self.frame)
        self.lbl_hak_2.setStyleSheet("background-color: #ecf0f1;\n"
                                     "border: 1px solid #bdc3c7;\n"
                                     "border-radius: 4px;")
        self.lbl_hak_2.setText("")
        self.lbl_hak_2.setObjectName("lbl_hak_2")
        self.horizontalLayout.addWidget(self.lbl_hak_2)

        self.lbl_hak_3 = QtWidgets.QLabel(self.frame)
        self.lbl_hak_3.setStyleSheet("background-color: #ecf0f1;\n"
                                     "border: 1px solid #bdc3c7;\n"
                                     "border-radius: 4px;")
        self.lbl_hak_3.setText("")
        self.lbl_hak_3.setObjectName("lbl_hak_3")
        self.horizontalLayout.addWidget(self.lbl_hak_3)

        self.horizontalLayout_2.addLayout(self.horizontalLayout)
        self.gridLayout.addLayout(self.horizontalLayout_2, 1, 0, 1, 1)
        self.verticalLayout.addWidget(self.frame)

        self.lbl_uzerinizde_bulunan_kitaplar = QtWidgets.QLabel(self.centralwidget)
        self.lbl_uzerinizde_bulunan_kitaplar.setObjectName("lbl_uzerinizde_bulunan_kitaplar")
        self.verticalLayout.addWidget(self.lbl_uzerinizde_bulunan_kitaplar)

        self.tbl_aktif_kitaplar = QtWidgets.QTableWidget(self.centralwidget)
        self.tbl_aktif_kitaplar.setObjectName("tbl_aktif_kitaplar")
        self.tbl_aktif_kitaplar.setColumnCount(3)
        self.tbl_aktif_kitaplar.setRowCount(0)
        item = QtWidgets.QTableWidgetItem()
        self.tbl_aktif_kitaplar.setHorizontalHeaderItem(0, item)
        item = QtWidgets.QTableWidgetItem()
        self.tbl_aktif_kitaplar.setHorizontalHeaderItem(1, item)
        item = QtWidgets.QTableWidgetItem()
        self.tbl_aktif_kitaplar.setHorizontalHeaderItem(2, item)
        self.tbl_aktif_kitaplar.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.verticalLayout.addWidget(self.tbl_aktif_kitaplar)

        self.lbl_okuma_gecmisim = QtWidgets.QLabel(self.centralwidget)
        self.lbl_okuma_gecmisim.setObjectName("lbl_okuma_gecmisim")
        self.verticalLayout.addWidget(self.lbl_okuma_gecmisim)

        self.tbl_okuma_gecmisi = QtWidgets.QTableWidget(self.centralwidget)
        self.tbl_okuma_gecmisi.setObjectName("tbl_okuma_gecmisi")
        self.tbl_okuma_gecmisi.setColumnCount(3)
        self.tbl_okuma_gecmisi.setRowCount(0)
        item = QtWidgets.QTableWidgetItem()
        self.tbl_okuma_gecmisi.setHorizontalHeaderItem(0, item)
        item = QtWidgets.QTableWidgetItem()
        self.tbl_okuma_gecmisi.setHorizontalHeaderItem(1, item)
        item = QtWidgets.QTableWidgetItem()
        self.tbl_okuma_gecmisi.setHorizontalHeaderItem(2, item)
        self.tbl_okuma_gecmisi.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.verticalLayout.addWidget(self.tbl_okuma_gecmisi)

        self.btn_guvenli_cikis = QtWidgets.QPushButton(self.centralwidget)
        self.btn_guvenli_cikis.setObjectName("btn_guvenli_cikis")
        self.verticalLayout.addWidget(self.btn_guvenli_cikis)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QtWidgets.QMenuBar(MainWindow)
        self.menubar.setGeometry(QtCore.QRect(0, 0, 800, 33))
        self.menubar.setObjectName("menubar")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "Kütüphane Otomasyonu-Kullanıcı Kişisel Takip Paneli"))
        self.lbl_kisisel_takip_paneli.setText(_translate("MainWindow", "Kullanıcı Kişisel Takip Paneli"))
        self.lbl_hosgeldin.setText(_translate("MainWindow", "Hoş Geldin, Ad Soyad | Kullanıcı Adı:"))
        self.lbl_puan_rozet.setText(_translate("MainWindow", "Puan: -- | Rozet: --"))
        self.lbl_uzerinizde_bulunan_kitaplar.setText(_translate("MainWindow", "Şuan Üzerinizde Bulunan Kitaplar"))
        item = self.tbl_aktif_kitaplar.horizontalHeaderItem(0)
        item.setText(_translate("MainWindow", "Kitap Adı"))
        item = self.tbl_aktif_kitaplar.horizontalHeaderItem(1)
        item.setText(_translate("MainWindow", "Alış Tarihi"))
        item = self.tbl_aktif_kitaplar.horizontalHeaderItem(2)
        item.setText(_translate("MainWindow", "Son Teslim Tarihi"))
        self.lbl_okuma_gecmisim.setText(_translate("MainWindow", "Okuma Geçmişim"))
        item = self.tbl_okuma_gecmisi.horizontalHeaderItem(0)
        item.setText(_translate("MainWindow", "Kitap Adı"))
        item = self.tbl_okuma_gecmisi.horizontalHeaderItem(1)
        item.setText(_translate("MainWindow", "Alış Tarihi"))
        item = self.tbl_okuma_gecmisi.horizontalHeaderItem(2)
        item.setText(_translate("MainWindow", "Teslim Tarihi"))
        self.btn_guvenli_cikis.setText(_translate("MainWindow", "Güvenli Çıkış"))
        self.setFixedSize(800, 800)