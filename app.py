import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = "sweet_crumb_secret_key"

# ==============================
# LOGIN CONFIGURATION
# ==============================

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")

ADMIN_PASSWORD_HASH = generate_password_hash(
    os.environ.get("ADMIN_PASSWORD", "SweetCrumb2026!")
)

# ==============================
# LOGIN REQUIRED
# ==============================

@app.before_request
def require_login():
    if request.endpoint in ("login", "static"):
        return

    if not session.get("logged_in"):
        return redirect(url_for("login"))


# ==============================
# LOGIN PAGE
# ==============================

@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if (
            username == ADMIN_USERNAME
            and check_password_hash(ADMIN_PASSWORD_HASH, password)
        ):
            session.clear()
            session["logged_in"] = True
            session["username"] = username

            flash("Login successful. Welcome back!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


# ==============================
# LOGOUT
# ==============================

@app.route("/logout")
def logout():

    session.clear()

    flash("You have successfully logged out.", "success")

    return redirect(url_for("login"))


# ==============================
# KONEKSI DATABASE
# ==============================
def connect_database():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Edrikroot221206",
            database="sweet_crumb_pastry"
        )
        return connection

    except Error as e:
        print("Gagal terhubung ke database:", e)
        return None


# ==============================
# DASHBOARD
# ==============================
@app.route("/")
def dashboard():
    connection = connect_database()

    total_produk = 0
    total_pelanggan = 0
    total_penjualan = 0

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute("SELECT COUNT(*) FROM Produk")
            total_produk = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Pelanggan")
            total_pelanggan = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Penjualan")
            total_penjualan = cursor.fetchone()[0]

        except Error as e:
            print("Gagal mengambil data dashboard:", e)

        finally:
            cursor.close()
            connection.close()

    return render_template(
        "dashboard.html",
        total_produk=total_produk,
        total_pelanggan=total_pelanggan,
        total_penjualan=total_penjualan
    )


# ==============================
# HALAMAN PRODUK
# ==============================
@app.route("/products")
def products():
    connection = connect_database()
    data_produk = []

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute("""
                SELECT * FROM Produk
                ORDER BY CAST(SUBSTRING(id_produk, 2) AS UNSIGNED) ASC
            """)
            data_produk = cursor.fetchall()

        except Error as e:
            print("Gagal mengambil data produk:", e)

        finally:
            cursor.close()
            connection.close()

    return render_template("products.html", products=data_produk)

# ==============================
# TAMBAH PRODUK (CREATE)
# ==============================
@app.route("/products/add", methods=["POST"])
def add_product():
    id_produk = request.form["id_produk"].strip().upper()
    nama_produk = request.form["nama_produk"].strip()
    harga = request.form["harga"]
    stok = request.form["stok"]

    connection = connect_database()

    if connection:
        cursor = connection.cursor()

        query = """
        INSERT INTO Produk (id_produk, nama_produk, harga, stok)
        VALUES (%s, %s, %s, %s)
        """

        values = (id_produk, nama_produk, harga, stok)

        try:
            cursor.execute(query, values)
            connection.commit()

        except Error as e:
            connection.rollback()
            print("Gagal menambahkan produk:", e)

        finally:
            cursor.close()
            connection.close()

    return redirect(url_for("products"))


# ==============================
# UPDATE PRODUK
# ==============================
@app.route("/products/update/<id_produk>", methods=["POST"])
def update_product(id_produk):
    nama_produk = request.form["nama_produk"].strip()
    harga = request.form["harga"]
    stok = request.form["stok"]

    connection = connect_database()

    if connection:
        cursor = connection.cursor()

        query = """
        UPDATE Produk
        SET nama_produk = %s, harga = %s, stok = %s
        WHERE id_produk = %s
        """

        values = (nama_produk, harga, stok, id_produk)

        try:
            cursor.execute(query, values)
            connection.commit()

            print(f"Produk {id_produk} berhasil diperbarui!")

        except Error as e:
            connection.rollback()
            print("Gagal mengubah produk:", e)

        finally:
            cursor.close()
            connection.close()

    return redirect(url_for("products"))


# ==============================
# DELETE PRODUK
# ==============================
@app.route("/products/delete/<id_produk>", methods=["POST"])
def delete_product(id_produk):
    connection = connect_database()

    if connection:
        cursor = connection.cursor()

        query = """
        DELETE FROM Produk
        WHERE id_produk = %s
        """

        try:
            cursor.execute(query, (id_produk,))
            connection.commit()

            print(f"Produk {id_produk} berhasil dihapus!")

        except Error as e:
            connection.rollback()
            print("Gagal menghapus produk:", e)

        finally:
            cursor.close()
            connection.close()

    return redirect(url_for("products"))


# ==============================
# HALAMAN BAHAN BAKU
# ==============================
@app.route("/raw-materials")
def raw_materials():
    connection = connect_database()
    materials = []
    suppliers = []

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute("""
                SELECT
                    b.id_bahan,
                    b.nama_bahan,
                    b.id_supplier,
                    s.nama_supplier,
                    b.satuan,
                    b.stok,
                    b.harga
                FROM Bahan_Baku b
                LEFT JOIN Supplier s
                    ON b.id_supplier = s.id_supplier
                ORDER BY CAST(SUBSTRING(b.id_bahan, 2) AS UNSIGNED) ASC
            """)
            materials = cursor.fetchall()

            cursor.execute("""
                SELECT id_supplier, nama_supplier
                FROM Supplier
                ORDER BY id_supplier
            """)
            suppliers = cursor.fetchall()

        except Error as e:
            print("Gagal mengambil data bahan baku:", e)

        finally:
            cursor.close()
            connection.close()

    return render_template(
        "raw_materials.html",
        materials=materials,
        suppliers=suppliers
    )


# ==============================
# TAMBAH BAHAN BAKU
# ==============================
@app.route("/raw-materials/add", methods=["POST"])
def add_raw_material():
    id_bahan = request.form["id_bahan"].strip().upper()
    id_supplier = request.form["id_supplier"]
    nama_bahan = request.form["nama_bahan"].strip()
    satuan = request.form["satuan"].strip()
    stok = request.form["stok"]
    harga = request.form["harga"]

    connection = connect_database()

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute("""
                INSERT INTO Bahan_Baku
                (id_bahan, id_supplier, nama_bahan, satuan, stok, harga)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                id_bahan,
                id_supplier,
                nama_bahan,
                satuan,
                stok,
                harga
            ))

            connection.commit()
            flash("Raw material added successfully.", "success")

        except Error as e:
            connection.rollback()
            print("Gagal menambahkan bahan baku:", e)
            flash("Failed to add raw material. Check the entered data.", "danger")

        finally:
            cursor.close()
            connection.close()

    return redirect(url_for("raw_materials"))


# ==============================
# UPDATE BAHAN BAKU
# ==============================
@app.route("/raw-materials/update/<id_bahan>", methods=["POST"])
def update_raw_material(id_bahan):
    id_supplier = request.form["id_supplier"]
    nama_bahan = request.form["nama_bahan"].strip()
    satuan = request.form["satuan"].strip()
    stok = request.form["stok"]
    harga = request.form["harga"]

    connection = connect_database()

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute("""
                UPDATE Bahan_Baku
                SET
                    id_supplier = %s,
                    nama_bahan = %s,
                    satuan = %s,
                    stok = %s,
                    harga = %s
                WHERE id_bahan = %s
            """, (
                id_supplier,
                nama_bahan,
                satuan,
                stok,
                harga,
                id_bahan
            ))

            connection.commit()
            flash("Raw material updated successfully.", "success")

        except Error as e:
            connection.rollback()
            print("Gagal mengubah bahan baku:", e)
            flash("Failed to update raw material.", "danger")

        finally:
            cursor.close()
            connection.close()

    return redirect(url_for("raw_materials"))


# ==============================
# DELETE BAHAN BAKU
# ==============================
@app.route("/raw-materials/delete/<id_bahan>", methods=["POST"])
def delete_raw_material(id_bahan):
    connection = connect_database()

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute("""
                DELETE FROM Bahan_Baku
                WHERE id_bahan = %s
            """, (id_bahan,))

            connection.commit()
            flash("Raw material deleted successfully.", "success")

        except Error as e:
            connection.rollback()
            print("Gagal menghapus bahan baku:", e)
            flash(
                "This material cannot be deleted because it is used in a purchase transaction.",
                "danger"
            )

        finally:
            cursor.close()
            connection.close()

    return redirect(url_for("raw_materials"))


# ==============================
# SALES PAGE
# ==============================

@app.route("/sales")
def sales():
    connection = connect_database()

    data_penjualan = []
    data_pelanggan = []
    data_karyawan = []
    data_produk = []

    if connection:
        cursor = connection.cursor()

        try:
            # ==============================
            # DATA TRANSAKSI PENJUALAN
            # ==============================
            cursor.execute("""
                SELECT
                    p.id_penjualan,
                    p.tanggal,
                    pl.nama_pelanggan,
                    k.nama_karyawan,
                    p.metode_bayar,
                    p.total
                FROM Penjualan p
                LEFT JOIN Pelanggan pl
                    ON p.id_pelanggan = pl.id_pelanggan
                LEFT JOIN Karyawan k
                    ON p.id_karyawan = k.id_karyawan
                ORDER BY CAST(SUBSTRING(p.id_penjualan, 2) AS UNSIGNED) ASC
            """)
            data_penjualan = cursor.fetchall()


            # ==============================
            # DATA PELANGGAN
            # ==============================
            cursor.execute("""
                SELECT
                    id_pelanggan,
                    nama_pelanggan
                FROM Pelanggan
                ORDER BY nama_pelanggan
            """)
            data_pelanggan = cursor.fetchall()


            # ==============================
            # DATA KARYAWAN
            # ==============================
            cursor.execute("""
                SELECT
                    id_karyawan,
                    nama_karyawan
                FROM Karyawan
                ORDER BY nama_karyawan
            """)
            data_karyawan = cursor.fetchall()


            # ==============================
            # DATA PRODUK
            # ==============================
            cursor.execute("""
                SELECT
                    id_produk,
                    nama_produk,
                    harga,
                    stok
                FROM Produk
                ORDER BY nama_produk
            """)
            data_produk = cursor.fetchall()


        except Error as e:
            print("Gagal mengambil data penjualan:", e)

        finally:
            cursor.close()
            connection.close()


    # ==============================
    # RENDER SALES PAGE
    # ==============================
    return render_template(
        "sales.html",
        sales=data_penjualan,
        customers=data_pelanggan,
        employees=data_karyawan,
        products=data_produk
    )

# ==============================
# ADD NEW CUSTOMER (AJAX)
# ==============================


@app.route("/customers/add", methods=["POST"])
def add_customer():
    connection = connect_database()

    if not connection:
        return jsonify({
            "success": False,
            "message": "Gagal terhubung ke database."
        }), 500

    cursor = connection.cursor()

    try:
        nama_pelanggan = request.form.get("nama_pelanggan", "").strip()
        no_hp = request.form.get("no_hp", "").strip() or None
        alamat = request.form.get("alamat", "").strip() or None

        if not nama_pelanggan:
            raise ValueError("Nama pelanggan wajib diisi.")

        # Generate Customer ID: C001, C002, C003, dst.
        cursor.execute("""
            SELECT COALESCE(
                MAX(CAST(SUBSTRING(id_pelanggan, 2) AS UNSIGNED)),
                0
            )
            FROM Pelanggan
            WHERE id_pelanggan REGEXP '^C[0-9]+$'
        """)

        hasil = cursor.fetchone()
        nomor_terakhir = int(hasil[0] or 0)

        id_pelanggan_baru = f"C{nomor_terakhir + 1:03d}"

        # Insert new customer
        cursor.execute("""
            INSERT INTO Pelanggan (
                id_pelanggan,
                nama_pelanggan,
                no_hp,
                alamat
            )
            VALUES (%s, %s, %s, %s)
        """, (
            id_pelanggan_baru,
            nama_pelanggan,
            no_hp,
            alamat
        ))

        connection.commit()

        return jsonify({
            "success": True,
            "id_pelanggan": id_pelanggan_baru,
            "nama_pelanggan": nama_pelanggan,
            "message": "Customer successfully added."
        })

    except Exception as e:
        import traceback
        traceback.print_exc()

        connection.rollback()

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

    finally:
        cursor.close()
        connection.close()


# ==============================
# UPDATE SALES TRANSACTION
# ==============================

@app.route("/sales/update/<id_penjualan>", methods=["POST"])
def update_sale(id_penjualan):
    connection = connect_database()

    if not connection:
        return "Gagal terhubung ke database.", 500

    cursor = connection.cursor()

    try:
        id_pelanggan = request.form.get("id_pelanggan")
        id_karyawan = request.form.get("id_karyawan")
        metode_bayar = request.form.get("metode_bayar")

        id_produk_list = request.form.getlist("id_produk[]")
        jumlah_list = request.form.getlist("jumlah[]")

        if not id_pelanggan or not id_karyawan or not metode_bayar:
            raise ValueError("Lengkapi informasi transaksi.")

        if len(id_produk_list) != len(jumlah_list):
            raise ValueError("Data produk tidak valid.")

        if not id_produk_list:
            raise ValueError("Transaksi harus memiliki minimal satu produk.")

        # Pastikan transaksi tersedia
        cursor.execute("""
            SELECT id_penjualan
            FROM Penjualan
            WHERE id_penjualan = %s
            FOR UPDATE
        """, (id_penjualan,))

        if not cursor.fetchone():
            raise ValueError("Transaksi tidak ditemukan.")

        # Ambil seluruh detail lama
        cursor.execute("""
            SELECT id_produk, jumlah
            FROM Detail_Penjualan
            WHERE id_penjualan = %s
        """, (id_penjualan,))

        detail_lama = cursor.fetchall()

        # Kembalikan stok dari transaksi lama
        for detail in detail_lama:
            cursor.execute("""
                UPDATE Produk
                SET stok = stok + %s
                WHERE id_produk = %s
            """, (detail[1], detail[0]))

        # Validasi produk baru
        daftar_produk = []
        kebutuhan_stok = {}
        total = 0

        for id_produk, jumlah_input in zip(id_produk_list, jumlah_list):

            if not id_produk:
                raise ValueError("Pilih produk pada setiap baris.")

            try:
                jumlah = int(jumlah_input)
            except (ValueError, TypeError):
                raise ValueError("Jumlah produk tidak valid.")

            if jumlah <= 0:
                raise ValueError("Jumlah produk harus lebih dari 0.")

            cursor.execute("""
                SELECT harga, stok
                FROM Produk
                WHERE id_produk = %s
                FOR UPDATE
            """, (id_produk,))

            produk = cursor.fetchone()

            if not produk:
                raise ValueError("Produk tidak ditemukan.")

            harga, stok = produk
            subtotal = harga * jumlah

            daftar_produk.append({
                "id_produk": id_produk,
                "jumlah": jumlah,
                "subtotal": subtotal
            })

            kebutuhan_stok[id_produk] = (
                kebutuhan_stok.get(id_produk, 0) + jumlah
            )

            total += subtotal

        # Validasi stok setelah stok transaksi lama dikembalikan
        for id_produk, total_jumlah in kebutuhan_stok.items():

            cursor.execute("""
                SELECT stok
                FROM Produk
                WHERE id_produk = %s
                FOR UPDATE
            """, (id_produk,))

            stok = cursor.fetchone()[0]

            if total_jumlah > stok:
                raise ValueError(
                    f"Stok produk {id_produk} tidak mencukupi. "
                    f"Stok tersedia: {stok}."
                )

        # Hapus detail lama
        cursor.execute("""
            DELETE FROM Detail_Penjualan
            WHERE id_penjualan = %s
        """, (id_penjualan,))

        # Update header transaksi
        cursor.execute("""
            UPDATE Penjualan
            SET id_pelanggan = %s,
                id_karyawan = %s,
                metode_bayar = %s,
                total = %s
            WHERE id_penjualan = %s
        """, (
            id_pelanggan,
            id_karyawan,
            metode_bayar,
            total,
            id_penjualan
        ))

        # Cari nomor detail terakhir
        cursor.execute("""
            SELECT COALESCE(
                MAX(CAST(SUBSTRING(id_detail_jual, 3) AS UNSIGNED)),
                0
            )
            FROM Detail_Penjualan
            WHERE id_detail_jual REGEXP '^DJ[0-9]+$'
        """)

        nomor_detail = int(cursor.fetchone()[0] or 0)

        # Simpan detail baru dan kurangi stok
        for item in daftar_produk:

            nomor_detail += 1
            id_detail_baru = f"DJ{nomor_detail:03d}"

            cursor.execute("""
                INSERT INTO Detail_Penjualan (
                    id_detail_jual,
                    id_penjualan,
                    id_produk,
                    jumlah,
                    subtotal
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                id_detail_baru,
                id_penjualan,
                item["id_produk"],
                item["jumlah"],
                item["subtotal"]
            ))

            cursor.execute("""
                UPDATE Produk
                SET stok = stok - %s
                WHERE id_produk = %s
            """, (
                item["jumlah"],
                item["id_produk"]
            ))

        connection.commit()

        return redirect(url_for("sales"))

    except (Error, ValueError) as e:
        connection.rollback()
        print("Gagal memperbarui transaksi:", e)

        flash(f"Gagal memperbarui transaksi: {e}", "danger")

        return redirect(
            request.referrer or url_for("sales")
        )

    finally:
        cursor.close()
        connection.close()

# DELETE SALES TRANSACTION
@app.route("/sales/delete/<id_penjualan>", methods=["POST"])
def delete_sale(id_penjualan):
    connection = connect_database()

    if not connection:
        return "Gagal terhubung ke database.", 500

    cursor = connection.cursor()

    try:
        # GET SALES DETAILS
        cursor.execute("""
            SELECT id_produk, jumlah
            FROM Detail_Penjualan
            WHERE id_penjualan = %s
        """, (id_penjualan,))

        details = cursor.fetchall()

        # RESTORE PRODUCT STOCK
        for detail in details:
            id_produk = detail[0]
            jumlah = detail[1]

            cursor.execute("""
                UPDATE Produk
                SET stok = stok + %s
                WHERE id_produk = %s
            """, (jumlah, id_produk))

        # DELETE SALES DETAILS
        cursor.execute("""
            DELETE FROM Detail_Penjualan
            WHERE id_penjualan = %s
        """, (id_penjualan,))

        # DELETE SALES TRANSACTION
        cursor.execute("""
            DELETE FROM Penjualan
            WHERE id_penjualan = %s
        """, (id_penjualan,))

        connection.commit()

        return redirect(url_for("sales"))

    except Error as e:
        connection.rollback()
        print("Gagal menghapus transaksi:", e)
        return f"Gagal menghapus transaksi: {e}", 500

    finally:
        cursor.close()
        connection.close()

# EDIT SALES TRANSACTION
@app.route("/sales/edit/<id_penjualan>")
def edit_sale(id_penjualan):
    connection = connect_database()

    data_transaksi = None
    data_detail = []

    if connection:
        cursor = connection.cursor()

        try:
            # TRANSACTION HEADER
            cursor.execute("""
                SELECT
                    p.id_penjualan,
                    p.tanggal,
                    p.id_pelanggan,
                    p.id_karyawan,
                    p.metode_bayar,
                    p.status_bayar,
                    p.total
                FROM Penjualan p
                WHERE p.id_penjualan = %s
            """, (id_penjualan,))

            data_transaksi = cursor.fetchone()

            # TRANSACTION DETAILS
            if data_transaksi:
                cursor.execute("""
                    SELECT
                        dp.id_produk,
                        dp.jumlah
                    FROM Detail_Penjualan dp
                    WHERE dp.id_penjualan = %s
                """, (id_penjualan,))

                data_detail = cursor.fetchall()

            # CUSTOMERS
            cursor.execute("""
                SELECT id_pelanggan, nama_pelanggan
                FROM Pelanggan
                ORDER BY nama_pelanggan
            """)
            data_pelanggan = cursor.fetchall()

            # EMPLOYEES
            cursor.execute("""
                SELECT id_karyawan, nama_karyawan
                FROM Karyawan
                ORDER BY nama_karyawan
            """)
            data_karyawan = cursor.fetchall()

            # PRODUCTS
            cursor.execute("""
                SELECT id_produk, nama_produk, harga, stok
                FROM Produk
                ORDER BY nama_produk
            """)
            data_produk = cursor.fetchall()

        except Error as e:
            print("Gagal mengambil data untuk edit transaksi:", e)

        finally:
            cursor.close()
            connection.close()

    if not data_transaksi:
        return "Transaksi tidak ditemukan.", 404

    return render_template(
        "sales_edit.html",
        transaction=data_transaksi,
        details=data_detail,
        customers=data_pelanggan,
        employees=data_karyawan,
        products=data_produk
    )


# ==============================
# SALES TRANSACTION DETAIL
# ==============================

@app.route("/sales/<id_penjualan>")
def sales_detail(id_penjualan):
    connection = connect_database()

    data_transaksi = None
    data_detail = []

    if connection:
        cursor = connection.cursor()

        try:
            # TRANSACTION HEADER
            cursor.execute("""
                SELECT
                    p.id_penjualan,
                    p.tanggal,
                    pl.nama_pelanggan,
                    k.nama_karyawan,
                    p.metode_bayar,
                    p.status_bayar,
                    p.total,
                    pl.no_hp,
                    pl.alamat
                FROM Penjualan p
                LEFT JOIN Pelanggan pl
                    ON p.id_pelanggan = pl.id_pelanggan
                LEFT JOIN Karyawan k
                    ON p.id_karyawan = k.id_karyawan
                WHERE p.id_penjualan = %s
            """, (id_penjualan,))

            data_transaksi = cursor.fetchone()

            # TRANSACTION DETAILS
            if data_transaksi:
                cursor.execute("""
                    SELECT
                        dp.id_produk,
                        pr.nama_produk,
                        pr.harga,
                        dp.jumlah,
                        dp.subtotal
                    FROM Detail_Penjualan dp
                    JOIN Produk pr
                        ON dp.id_produk = pr.id_produk
                    WHERE dp.id_penjualan = %s
                """, (id_penjualan,))

                data_detail = cursor.fetchall()

        except Error as e:
            print("Gagal mengambil detail transaksi:", e)

        finally:
            cursor.close()
            connection.close()

    if not data_transaksi:
        return "Transaksi tidak ditemukan.", 404

    return render_template(
        "sales_detail.html",
        transaction=data_transaksi,
        details=data_detail
    )


# ==============================
# ADD NEW SALES TRANSACTION
# ==============================

@app.route("/sales/add", methods=["POST"])
def add_sale():
    connection = connect_database()

    if not connection:
        return "Gagal terhubung ke database.", 500

    cursor = connection.cursor()

    try:
        id_pelanggan = request.form.get("id_pelanggan")
        id_karyawan = request.form.get("id_karyawan")
        metode_bayar = request.form.get("metode_bayar")

        id_produk_list = request.form.getlist("id_produk[]")
        jumlah_list = request.form.getlist("jumlah[]")

        if not id_pelanggan or not id_karyawan or not metode_bayar:
            raise ValueError("Lengkapi informasi transaksi.")

        if len(id_produk_list) != len(jumlah_list):
            raise ValueError("Data produk tidak valid.")

        if not id_produk_list:
            raise ValueError("Tambahkan minimal satu produk.")

        # Validasi setiap baris produk
        daftar_produk = []
        total = 0
        kebutuhan_stok = {}

        for id_produk, jumlah_input in zip(id_produk_list, jumlah_list):

            if not id_produk:
                raise ValueError("Pilih produk pada setiap baris.")

            try:
                jumlah = int(jumlah_input)
            except (ValueError, TypeError):
                raise ValueError("Jumlah produk tidak valid.")

            if jumlah <= 0:
                raise ValueError("Jumlah produk harus lebih dari 0.")

            cursor.execute("""
                SELECT harga, stok
                FROM Produk
                WHERE id_produk = %s
                FOR UPDATE
            """, (id_produk,))

            produk = cursor.fetchone()

            if not produk:
                raise ValueError("Produk tidak ditemukan.")

            harga, stok = produk
            subtotal = harga * jumlah

            daftar_produk.append({
                "id_produk": id_produk,
                "jumlah": jumlah,
                "subtotal": subtotal
            })

            total += subtotal

            kebutuhan_stok[id_produk] = (
                kebutuhan_stok.get(id_produk, 0) + jumlah
            )

        # Validasi total stok, termasuk jika produk yang sama
        # dimasukkan pada lebih dari satu baris.
        for id_produk, total_jumlah in kebutuhan_stok.items():

            cursor.execute("""
                SELECT stok
                FROM Produk
                WHERE id_produk = %s
                FOR UPDATE
            """, (id_produk,))

            stok = cursor.fetchone()[0]

            if total_jumlah > stok:
                raise ValueError(
                    f"Stok produk {id_produk} tidak mencukupi. "
                    f"Stok tersedia: {stok}."
                )

        # Generate ID Penjualan
        cursor.execute("""
            SELECT COALESCE(
                MAX(CAST(SUBSTRING(id_penjualan, 2) AS UNSIGNED)),
                0
            )
            FROM Penjualan
            WHERE id_penjualan REGEXP '^J[0-9]+$'
        """)

        nomor_penjualan = int(cursor.fetchone()[0] or 0) + 1
        id_penjualan_baru = f"J{nomor_penjualan:03d}"

        # Simpan header transaksi
        cursor.execute("""
            INSERT INTO Penjualan (
                id_penjualan,
                tanggal,
                id_pelanggan,
                id_karyawan,
                total,
                metode_bayar,
                status_bayar
            )
            VALUES (%s, CURDATE(), %s, %s, %s, %s, %s)
        """, (
            id_penjualan_baru,
            id_pelanggan,
            id_karyawan,
            total,
            metode_bayar,
            "Lunas"
        ))

        # Cari nomor detail terakhir
        cursor.execute("""
            SELECT COALESCE(
                MAX(CAST(SUBSTRING(id_detail_jual, 3) AS UNSIGNED)),
                0
            )
            FROM Detail_Penjualan
            WHERE id_detail_jual REGEXP '^DJ[0-9]+$'
        """)

        nomor_detail = int(cursor.fetchone()[0] or 0)

        # Simpan seluruh detail dan kurangi stok
        for item in daftar_produk:

            nomor_detail += 1
            id_detail_baru = f"DJ{nomor_detail:03d}"

            cursor.execute("""
                INSERT INTO Detail_Penjualan (
                    id_detail_jual,
                    id_penjualan,
                    id_produk,
                    jumlah,
                    subtotal
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                id_detail_baru,
                id_penjualan_baru,
                item["id_produk"],
                item["jumlah"],
                item["subtotal"]
            ))

            cursor.execute("""
                UPDATE Produk
                SET stok = stok - %s
                WHERE id_produk = %s
            """, (
                item["jumlah"],
                item["id_produk"]
            ))

        connection.commit()

        print("Transaksi berhasil disimpan:", id_penjualan_baru)

    except Exception as e:
        import traceback

        connection.rollback()

        print("Gagal menyimpan transaksi:")
        traceback.print_exc()

        return f"Gagal menyimpan transaksi: {e}", 400

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("sales"))



# ==============================
# ANALISIS DATA
# ==============================
@app.route("/analysis")
def analysis():
    connection = connect_database()

    total_revenue = 0
    total_transactions = 0
    best_selling_products = []
    daily_sales = []
    payment_methods = []

    if connection:
        cursor = connection.cursor()

        try:
            # Total penjualan
            cursor.execute("""
                SELECT COALESCE(SUM(total), 0)
                FROM Penjualan
            """)
            total_revenue = cursor.fetchone()[0]

            # Jumlah transaksi
            cursor.execute("""
                SELECT COUNT(*)
                FROM Penjualan
            """)
            total_transactions = cursor.fetchone()[0]

            # Produk terlaris
            cursor.execute("""
                SELECT p.nama_produk, SUM(dp.jumlah) AS total_terjual
                FROM Detail_Penjualan dp
                JOIN Produk p ON dp.id_produk = p.id_produk
                GROUP BY p.id_produk, p.nama_produk
                ORDER BY total_terjual DESC
            """)
            best_selling_products = cursor.fetchall()

            # Penjualan harian
            cursor.execute("""
                SELECT tanggal, SUM(total) AS total_penjualan
                FROM Penjualan
                GROUP BY tanggal
                ORDER BY tanggal
            """)
            daily_sales = cursor.fetchall()

            # Analisis metode pembayaran
            cursor.execute("""
                SELECT metode_bayar, COUNT(*) AS jumlah_transaksi
                FROM Penjualan
                GROUP BY metode_bayar
                ORDER BY jumlah_transaksi DESC
            """)

            payment_methods = cursor.fetchall()

        except Error as e:
            print("Gagal mengambil analisis data:", e)

        finally:
            cursor.close()
            connection.close()

    return render_template(
    "analysis.html",
    total_revenue=total_revenue,
    total_transactions=total_transactions,
    best_selling_products=best_selling_products,
    daily_sales=daily_sales,
    payment_methods=payment_methods
)

# ==============================
# PURCHASES
# ==============================

@app.route("/purchases")
def purchases():

    connection = connect_database()

    data_purchases = []
    data_suppliers = []
    data_employees = []
    data_materials = []

    if connection:
        cursor = connection.cursor()

        try:
            # DATA TRANSAKSI PEMBELIAN
            cursor.execute("""
                SELECT
                    p.id_pembelian,
                    p.tanggal,
                    s.nama_supplier,
                    k.nama_karyawan,
                    p.total
                FROM Pembelian p
                LEFT JOIN Supplier s
                    ON p.id_supplier = s.id_supplier
                LEFT JOIN Karyawan k
                    ON p.id_karyawan = k.id_karyawan
                ORDER BY CAST(SUBSTRING(p.id_pembelian, 3) AS UNSIGNED) ASC
            """)

            data_purchases = cursor.fetchall()

            # DATA SUPPLIER
            cursor.execute("""
                SELECT id_supplier, nama_supplier
                FROM Supplier
                ORDER BY nama_supplier
            """)

            data_suppliers = cursor.fetchall()

            # DATA EMPLOYEE
            cursor.execute("""
                SELECT id_karyawan, nama_karyawan
                FROM Karyawan
                ORDER BY nama_karyawan
            """)

            data_employees = cursor.fetchall()

            # DATA RAW MATERIAL
            cursor.execute("""
                SELECT id_bahan, nama_bahan, satuan, harga, id_supplier
                FROM Bahan_Baku
                ORDER BY nama_bahan
            """)
            data_materials = cursor.fetchall()

        except Exception as e:
            print("Error mengambil data pembelian:", e)

        finally:
            cursor.close()
            connection.close()

    return render_template(
        "purchases.html",
        purchases=data_purchases,
        suppliers=data_suppliers,
        employees=data_employees,
        materials=data_materials
    )



@app.route("/purchase_detail/<id_pembelian>")
def purchase_detail(id_pembelian):

    connection = connect_database()

    purchase = None
    purchase_details = []

    if connection:
        cursor = connection.cursor()

        try:
            # ==============================
            # PURCHASE INFORMATION
            # ==============================

            cursor.execute("""
                SELECT
                    p.id_pembelian,
                    p.tanggal,
                    s.nama_supplier,
                    s.no_hp,
                    s.alamat,
                    k.nama_karyawan,
                    p.total
                FROM Pembelian p
                LEFT JOIN Supplier s
                    ON p.id_supplier = s.id_supplier
                LEFT JOIN Karyawan k
                    ON p.id_karyawan = k.id_karyawan
                WHERE p.id_pembelian = %s
            """, (id_pembelian,))

            purchase = cursor.fetchone()


            # ==============================
            # PURCHASED RAW MATERIALS
            # ==============================

            cursor.execute("""
                SELECT
                    b.id_bahan,
                    b.nama_bahan,
                    b.satuan,
                    dp.jumlah,
                    dp.harga_satuan,
                    dp.subtotal
                FROM Detail_Pembelian dp
                JOIN Bahan_Baku b
                    ON dp.id_bahan = b.id_bahan
                WHERE dp.id_pembelian = %s
            """, (id_pembelian,))

            purchase_details = cursor.fetchall()

        except Exception as e:
            print("Error mengambil detail pembelian:", e)

        finally:
            cursor.close()
            connection.close()

    if purchase is None:
        return redirect(url_for("purchases"))

    return render_template(
        "purchase_detail.html",
        purchase=purchase,
        purchase_details=purchase_details
    )



@app.route("/add_purchase", methods=["POST"])
def add_purchase():

    connection = connect_database()

    if not connection:
        return redirect(url_for("purchases"))

    cursor = connection.cursor(buffered=True)

    try:
        id_supplier = request.form["id_supplier"]
        id_karyawan = request.form["id_karyawan"]

        # AMBIL SEMUA DETAIL BAHAN
        bahan_list = request.form.getlist("id_bahan[]")
        jumlah_list = request.form.getlist("jumlah[]")
        harga_list = request.form.getlist("harga_satuan[]")

        # VALIDASI FORM
        if not bahan_list or not (
            len(bahan_list) == len(jumlah_list) == len(harga_list)
        ):
            raise ValueError("Incomplete purchase details.")

        purchase_details = []
        total_pembelian = 0

        # VALIDASI SETIAP BAHAN
        for i in range(len(bahan_list)):

            id_bahan = bahan_list[i]
            jumlah = float(jumlah_list[i])
            harga_satuan = float(harga_list[i])

            if jumlah <= 0 or harga_satuan <= 0:
                raise ValueError("Quantity and price must be greater than zero.")

            # VALIDASI SUPPLIER
            cursor.execute("""
                SELECT id_bahan
                FROM Bahan_Baku
                WHERE id_bahan = %s
                  AND id_supplier = %s
            """, (id_bahan, id_supplier))

            if not cursor.fetchone():
                raise ValueError(
                    f"Raw material {id_bahan} does not belong to selected supplier."
                )

            subtotal = jumlah * harga_satuan
            total_pembelian += subtotal

            purchase_details.append({
                "id_bahan": id_bahan,
                "jumlah": jumlah,
                "harga_satuan": harga_satuan,
                "subtotal": subtotal
            })

        # GENERATE ID PEMBELIAN
        cursor.execute("""
            SELECT id_pembelian
            FROM Pembelian
            ORDER BY id_pembelian DESC
            LIMIT 1
        """)

        last_id = cursor.fetchone()

        if last_id:
            nomor = int(last_id[0][2:]) + 1
        else:
            nomor = 1

        id_pembelian = f"PB{nomor:03d}"

        # GENERATE NOMOR DETAIL BERIKUTNYA
        cursor.execute("""
            SELECT id_detail_beli
            FROM Detail_Pembelian
            ORDER BY id_detail_beli DESC
            LIMIT 1
        """)

        last_detail = cursor.fetchone()

        if last_detail:
            nomor_detail = int(last_detail[0][2:]) + 1
        else:
            nomor_detail = 1

        # INSERT HEADER PEMBELIAN
        cursor.execute("""
            INSERT INTO Pembelian (
                id_pembelian,
                tanggal,
                id_supplier,
                id_karyawan,
                total
            )
            VALUES (%s, CURDATE(), %s, %s, %s)
        """, (
            id_pembelian,
            id_supplier,
            id_karyawan,
            total_pembelian
        ))

        # INSERT SEMUA DETAIL PEMBELIAN
        for detail in purchase_details:

            id_detail = f"DP{nomor_detail:03d}"

            cursor.execute("""
                INSERT INTO Detail_Pembelian (
                    id_detail_beli,
                    id_pembelian,
                    id_bahan,
                    jumlah,
                    harga_satuan,
                    subtotal
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                id_detail,
                id_pembelian,
                detail["id_bahan"],
                detail["jumlah"],
                detail["harga_satuan"],
                detail["subtotal"]
            ))

            # UPDATE STOK BAHAN BAKU
            cursor.execute("""
                UPDATE Bahan_Baku
                SET stok = stok + %s
                WHERE id_bahan = %s
            """, (
                detail["jumlah"],
                detail["id_bahan"]
            ))

            nomor_detail += 1

        connection.commit()

        print("Purchase successfully added:", id_pembelian)

    except Exception as e:
        connection.rollback()
        print("Error menambahkan pembelian:", e)

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("purchases"))


@app.route("/edit_purchase/<id_pembelian>", methods=["GET", "POST"])
def edit_purchase(id_pembelian):

    connection = connect_database()

    if not connection:
        return redirect(url_for("purchases"))

    cursor = connection.cursor(buffered=True)

    try:
        if request.method == "POST":

            id_supplier = request.form["id_supplier"]
            id_karyawan = request.form["id_karyawan"]

            # AMBIL SEMUA DATA DETAIL DARI FORM
            detail_ids = request.form.getlist("id_detail_beli[]")
            bahan_ids = request.form.getlist("id_bahan[]")
            jumlah_list = request.form.getlist("jumlah[]")
            harga_list = request.form.getlist("harga_satuan[]")

            # VALIDASI JUMLAH DATA FORM
            if not detail_ids or not (
                len(detail_ids) == len(bahan_ids)
                == len(jumlah_list) == len(harga_list)
            ):
                raise ValueError("Incomplete purchase details.")

            # CEK PEMBELIAN
            cursor.execute("""
                SELECT id_pembelian
                FROM Pembelian
                WHERE id_pembelian = %s
            """, (id_pembelian,))

            if not cursor.fetchone():
                raise ValueError("Purchase not found.")

            # CEK ID DETAIL AGAR TIDAK ADA DATA YANG HILANG
            cursor.execute("""
                SELECT id_detail_beli
                FROM Detail_Pembelian
                WHERE id_pembelian = %s
            """, (id_pembelian,))

            existing_ids = {str(row[0]) for row in cursor.fetchall()}

            if set(detail_ids) != existing_ids:
                raise ValueError("Purchase detail IDs do not match.")

            # AMBIL DETAIL PEMBELIAN LAMA
            cursor.execute("""
                SELECT id_bahan, jumlah
                FROM Detail_Pembelian
                WHERE id_pembelian = %s
                FOR UPDATE
            """, (id_pembelian,))

            old_purchase_details = cursor.fetchall()

            # SIAPKAN DATA STOK
            total_pembelian = 0
            new_stock_details = []

            # UPDATE SETIAP DETAIL
            for i in range(len(detail_ids)):

                id_detail = detail_ids[i]
                id_bahan = bahan_ids[i]
                jumlah = float(jumlah_list[i])
                harga_satuan = float(harga_list[i])

                if jumlah <= 0 or harga_satuan <= 0:
                    raise ValueError("Quantity and price must be greater than zero.")

                # VALIDASI BAHAN SESUAI SUPPLIER
                cursor.execute("""
                    SELECT id_bahan
                    FROM Bahan_Baku
                    WHERE id_bahan = %s
                      AND id_supplier = %s
                """, (id_bahan, id_supplier))

                if not cursor.fetchone():
                    raise ValueError("Invalid raw material for selected supplier.")

                subtotal = jumlah * harga_satuan
                total_pembelian += subtotal

                new_stock_details.append((id_bahan, jumlah))

                cursor.execute("""
                    UPDATE Detail_Pembelian
                    SET id_bahan = %s,
                        jumlah = %s,
                        harga_satuan = %s,
                        subtotal = %s
                    WHERE id_detail_beli = %s
                      AND id_pembelian = %s
                """, (
                    id_bahan,
                    jumlah,
                    harga_satuan,
                    subtotal,
                    id_detail,
                    id_pembelian
                ))

            # KEMBALIKAN STOK DARI DETAIL LAMA
            for old_id_bahan, old_jumlah in old_purchase_details:
                cursor.execute("""
                    UPDATE Bahan_Baku
                    SET stok = stok - %s
                    WHERE id_bahan = %s
                """, (old_jumlah, old_id_bahan))

            # TAMBAHKAN STOK DARI DETAIL BARU
            for new_id_bahan, new_jumlah in new_stock_details:
                cursor.execute("""
                    UPDATE Bahan_Baku
                    SET stok = stok + %s
                    WHERE id_bahan = %s
                """, (new_jumlah, new_id_bahan))

            # UPDATE HEADER PEMBELIAN
            cursor.execute("""
                UPDATE Pembelian
                SET id_supplier = %s,
                    id_karyawan = %s,
                    total = %s
                WHERE id_pembelian = %s
            """, (
                id_supplier,
                id_karyawan,
                total_pembelian,
                id_pembelian
            ))

            connection.commit()

            print("Purchase successfully updated:", id_pembelian)

            return redirect(url_for("purchases"))

        # DATA UTAMA PEMBELIAN
        cursor.execute("""
            SELECT
                id_pembelian,
                tanggal,
                id_supplier,
                id_karyawan,
                total
            FROM Pembelian
            WHERE id_pembelian = %s
        """, (id_pembelian,))

        purchase = cursor.fetchone()

        if not purchase:
            return redirect(url_for("purchases"))

        # DATA SEMUA DETAIL PEMBELIAN
        cursor.execute("""
            SELECT
                id_detail_beli,
                id_bahan,
                jumlah,
                harga_satuan
            FROM Detail_Pembelian
            WHERE id_pembelian = %s
            ORDER BY id_detail_beli
        """, (id_pembelian,))

        purchase_details = cursor.fetchall()

        # DATA SUPPLIER
        cursor.execute("""
            SELECT id_supplier, nama_supplier
            FROM Supplier
            ORDER BY nama_supplier
        """)
        suppliers = cursor.fetchall()

        # DATA EMPLOYEE
        cursor.execute("""
            SELECT id_karyawan, nama_karyawan
            FROM Karyawan
            ORDER BY nama_karyawan
        """)
        employees = cursor.fetchall()

        # DATA RAW MATERIAL
        cursor.execute("""
            SELECT id_bahan, nama_bahan, satuan, harga, id_supplier
            FROM Bahan_Baku
            ORDER BY nama_bahan
        """)
        materials = cursor.fetchall()

        return render_template(
            "purchase_edit.html",
            purchase=purchase,
            purchase_details=purchase_details,
            suppliers=suppliers,
            employees=employees,
            materials=materials
        )

    except Exception as e:
        connection.rollback()
        print("Error mengedit pembelian:", e)
        return redirect(url_for("purchases"))

    finally:
        cursor.close()
        connection.close()


@app.route("/delete_purchase/<id_pembelian>", methods=["POST"])
def delete_purchase(id_pembelian):

    connection = connect_database()

    if not connection:
        return redirect(url_for("purchases"))

    cursor = connection.cursor()

    try:
        # AMBIL DETAIL PEMBELIAN SEBELUM DIHAPUS
        cursor.execute("""
            SELECT id_bahan, jumlah
            FROM Detail_Pembelian
            WHERE id_pembelian = %s
        """, (id_pembelian,))

        purchase_details = cursor.fetchall()

        # KURANGI STOK BAHAN BAKU
        for id_bahan, jumlah in purchase_details:
            cursor.execute("""
                UPDATE Bahan_Baku
                SET stok = stok - %s
                WHERE id_bahan = %s
            """, (jumlah, id_bahan))

        # HAPUS DETAIL PEMBELIAN TERLEBIH DAHULU
        cursor.execute("""
            DELETE FROM Detail_Pembelian
            WHERE id_pembelian = %s
        """, (id_pembelian,))

        # HAPUS DATA PEMBELIAN
        cursor.execute("""
            DELETE FROM Pembelian
            WHERE id_pembelian = %s
        """, (id_pembelian,))

        connection.commit()

        print("Purchase successfully deleted:", id_pembelian)

    except Exception as e:
        connection.rollback()
        print("Error menghapus pembelian:", e)

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("purchases"))


# ==============================
# MENJALANKAN WEB
# ==============================
if __name__ == "__main__":
    app.run(debug=True)



#cloudflared.exe tunnel --url http://localhost:5000