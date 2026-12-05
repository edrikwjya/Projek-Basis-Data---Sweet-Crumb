-- PROJECT DATABASE SWEET CRUMB PASTRY

DROP DATABASE IF EXISTS sweet_crumb_pastry;

CREATE DATABASE sweet_crumb_pastry
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE sweet_crumb_pastry;

CREATE TABLE Produk (
    id_produk VARCHAR(10) PRIMARY KEY,
    nama_produk VARCHAR(100) NOT NULL,
    harga DECIMAL(12,2) NOT NULL,
    stok INT NOT NULL DEFAULT 0
);

CREATE TABLE Supplier (
    id_supplier VARCHAR(10) PRIMARY KEY,
    nama_supplier VARCHAR(100) NOT NULL,
    no_hp VARCHAR(20),
    alamat VARCHAR(255)
);

CREATE TABLE Pelanggan (
    id_pelanggan VARCHAR(10) PRIMARY KEY,
    nama_pelanggan VARCHAR(100) NOT NULL,
    no_hp VARCHAR(20),
    alamat VARCHAR(255)
);

CREATE TABLE Karyawan (
    id_karyawan VARCHAR(10) PRIMARY KEY,
    nama_karyawan VARCHAR(100) NOT NULL,
    jabatan VARCHAR(50),
    no_hp VARCHAR(20)
);

CREATE TABLE Bahan_Baku (
    id_bahan VARCHAR(10) PRIMARY KEY,
    nama_bahan VARCHAR(100) NOT NULL,
    id_supplier VARCHAR(10) NOT NULL,
    satuan VARCHAR(30) NOT NULL,
    harga DECIMAL(12,2) NOT NULL,

    FOREIGN KEY (id_supplier)
    REFERENCES Supplier(id_supplier)
);

CREATE TABLE Pembelian (
    id_pembelian VARCHAR(10) PRIMARY KEY,
    tanggal DATE NOT NULL,
    id_supplier VARCHAR(10) NOT NULL,
    id_karyawan VARCHAR(10) NOT NULL,
    total DECIMAL(12,2) NOT NULL DEFAULT 0,

    FOREIGN KEY (id_supplier)
    REFERENCES Supplier(id_supplier),

    FOREIGN KEY (id_karyawan)
    REFERENCES Karyawan(id_karyawan)
);

CREATE TABLE Detail_Pembelian (
    id_detail_beli VARCHAR(10) PRIMARY KEY,
    id_pembelian VARCHAR(10) NOT NULL,
    id_bahan VARCHAR(10) NOT NULL,
    jumlah DECIMAL(10,2) NOT NULL,
    harga_satuan DECIMAL(12,2) NOT NULL,
    subtotal DECIMAL(12,2) NOT NULL DEFAULT 0,

    FOREIGN KEY (id_pembelian)
    REFERENCES Pembelian(id_pembelian),

    FOREIGN KEY (id_bahan)
    REFERENCES Bahan_Baku(id_bahan)
);

CREATE TABLE Penjualan (
    id_penjualan VARCHAR(10) PRIMARY KEY,
    tanggal DATE NOT NULL,
    id_pelanggan VARCHAR(10) NOT NULL,
    id_karyawan VARCHAR(10) NOT NULL,
    total DECIMAL(12,2) NOT NULL DEFAULT 0,
    metode_bayar VARCHAR(30),
    status_bayar VARCHAR(30),

    FOREIGN KEY (id_pelanggan)
    REFERENCES Pelanggan(id_pelanggan),

    FOREIGN KEY (id_karyawan)
    REFERENCES Karyawan(id_karyawan)
);

CREATE TABLE Detail_Penjualan (
    id_detail_jual VARCHAR(10) PRIMARY KEY,
    id_penjualan VARCHAR(10) NOT NULL,
    id_produk VARCHAR(10) NOT NULL,
    jumlah INT NOT NULL,
    subtotal DECIMAL(12,2) NOT NULL DEFAULT 0,

    FOREIGN KEY (id_penjualan)
    REFERENCES Penjualan(id_penjualan),

    FOREIGN KEY (id_produk)
    REFERENCES Produk(id_produk)
);

INSERT INTO Produk VALUES
('P001','Chocho Strip',8000,50),
('P002','Croissant Butter',15000,30),
('P003','Cake Vanilla',85000,10),
('P004','Nastar Keju',45000,25),
('P005','Roti Keju',9000,40),
('P006','Roti daging',10000,10),
('P007','Coffe Bun',12000,15),
('P008','Roti Gandum',15000,18);

INSERT INTO Supplier VALUES
('S01','Toko Bahan Sejahtera','6281234567001','Jl. Melati No. 5'),
('S02','CV Tepung Makmur','6281234567002','Jl. Kenanga No. 12'),
('S03','Supplier Butter Jaya','6281234567003','Jl. Anggrek No. 8');

INSERT INTO Bahan_Baku VALUES
('B01','Tepung Terigu','S01','kg',12000),
('B02','Gula Pasir','S01','kg',18000),
('B03','Butter','S03','kg',200000),
('B04','Telur','S02','butir',2000),
('B05','Coklat Bubuk','S01','kg',150000),
('B06','Minyak','S01','Liter',18000),
('B07','Ragi','S01','Gram',6000),
('B08','Susu bubuk','S01','Pcs',75000);

INSERT INTO Pelanggan VALUES
('C001','Andi Wijaya','6281298765001','Jl. Mawar No. 1'),
('C002','Budi Santoso','6281298765002','Jl. Dahlia No. 2'),
('C003','Citra Lestari','6281298765003','Jl. Flamboyan No. 3'),
('C004','Dewi Anggraini','6281298765004','Jl. Sawo No. 4'),
('C005','Eko Pratama','6281298765005','Jl. Rambutan No. 5'),
('C006','Ossi','6281298765006','Jl. Bundaran No. 6'),
('C007','Eliza','6281298765007','Jl. Wijaya No. 7'),
('C008','Wulan','6281298765008','Jl. Arya No. 8');

INSERT INTO Karyawan VALUES
('E001','Siti Rahma','Kasir','6281277766001'),
('E002','Joko Susilo','Baker','6281277766002'),
('E003','Rina Marlina','Admin','6281277766003'),
('E004','Arya Dirga','Baker','6281277766004');

INSERT INTO Pembelian VALUES
('PB001','2025-09-01','S01','E003',1710000),
('PB002','2025-09-05','S02','E003',100000),
('PB003','2025-09-10','S03','E003',1000000);

INSERT INTO Detail_Pembelian VALUES
('DP001','PB001','B01',10,12000,120000),
('DP002','PB001','B02',5,18000,90000),
('DP003','PB001','B05',4,150000,600000),
('DP004','PB001','B06',5,18000,90000),
('DP005','PB001','B07',100,6000,60000),
('DP006','PB001','B08',10,75000,750000),
('DP007','PB002','B04',50,2000,100000),
('DP008','PB003','B03',5,200000,1000000);

INSERT INTO Penjualan VALUES
('J001','2025-10-01','C001','E001',23000,'Tunai','Lunas'),
('J002','2025-10-01','C002','E001',15000,'QRIS','Lunas'),
('J003','2025-10-02','C001','E001',90000,'Transfer','Lunas'),
('J004','2025-10-02','C003','E001',53000,'Tunai','Lunas'),
('J005','2025-10-03','C004','E001',16000,'QRIS','Lunas');

INSERT INTO Detail_Penjualan VALUES
('DJ001','J001','P001',1,8000),
('DJ002','J001','P002',1,15000),
('DJ003','J002','P002',1,15000),
('DJ004','J003','P003',1,85000),
('DJ005','J004','P001',2,16000),
('DJ006','J004','P005',1,9000);

SELECT 'Produk' AS tabel, COUNT(*) AS jumlah FROM Produk
UNION ALL
SELECT 'Supplier', COUNT(*) FROM Supplier
UNION ALL
SELECT 'Bahan_Baku', COUNT(*) FROM Bahan_Baku
UNION ALL
SELECT 'Pelanggan', COUNT(*) FROM Pelanggan
UNION ALL
SELECT 'Karyawan', COUNT(*) FROM Karyawan
UNION ALL
SELECT 'Pembelian', COUNT(*) FROM Pembelian
UNION ALL
SELECT 'Detail_Pembelian', COUNT(*) FROM Detail_Pembelian
UNION ALL
SELECT 'Penjualan', COUNT(*) FROM Penjualan
UNION ALL
SELECT 'Detail_Penjualan', COUNT(*) FROM Detail_Penjualan;


	