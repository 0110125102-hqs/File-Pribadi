# app.py
# Aplikasi Manajemen Aktivitas Mahasiswa (dengan penyimpanan data)
# Memenuhi ketentuan: streamlit, variabel, if/match, looping, function, module

import streamlit as st              # module eksternal
import datetime                     # module standar
import csv                          # module standar (penyimpanan data)
import os                           # module standar

# ==========================
# Konstanta File
# ==========================
FILE_DATA = 'data_aktivitas.csv'

# ==========================
# Function Penyimpanan Data
# ==========================

def load_data():
    data = []
    if os.path.exists(FILE_DATA):
        with open(FILE_DATA, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:      # looping
                data.append(row)
    return data


def save_data(data):
    with open(FILE_DATA, mode='w', newline='', encoding='utf-8') as file:
        fieldnames = ['nama', 'kategori', 'tanggal', 'status']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for item in data:           # looping
            writer.writerow(item)


# ==========================
# Session State (agar data tidak hilang)
# ==========================
if 'aktivitas_list' not in st.session_state:
    st.session_state.aktivitas_list = load_data()

# ==========================
# Function Aplikasi (WAJIB FUNCTION)
# ==========================

def tambah_aktivitas(nama, kategori, tanggal, status):
    """Menambahkan aktivitas baru dan menyimpannya ke file"""
    data = {
        'nama': nama,
        'kategori': kategori,
        'tanggal': str(tanggal),
        'status': status
    }
    st.session_state.ak(data)
    save_data(st.session_state.aktivitas_list)


def tampilkan_aktivitas():
    """Menampilkan aktivitas dan mengubah status dengan ceklis"""
    if len(st.session_state.aktivitas_list) == 0:
        st.warning('Belum ada aktivitas')
    else:
        for i, act in enumerate(st.session_state.aktivitas_list):
            col1, col2 = st.columns([0.1, 0.9])

            # ceklis berdasarkan status
            checked = act['status'] == 'Selesai'

            with col1:
                selesai = st.checkbox('', value=checked, key=f'cek_{i}')

            with col2:
                st.write(f"{act['nama']} | {act['kategori']} | {act['tanggal']} | {act['status']}")

            # logika if: ubah status otomatis
            if selesai and act['status'] != 'Selesai':
                act['status'] = 'Selesai'
                save_data(st.session_state.aktivitas_list)

            elif not selesai and act['status'] == 'Selesai':
                act['status'] = 'Belum Selesai'
                save_data(st.session_state.aktivitas_list)



def hitung_statistik():
    """Menghitung jumlah aktivitas selesai dan belum"""
    selesai = 0
    belum = 0

    for act in st.session_state.aktivitas_list:
        if act['status'] == 'Selesai':
            selesai += 1
        else:
            belum += 1

    return selesai, belum


def halaman_beranda():
    """Halaman Beranda"""
    st.header('🏠 Beranda')
    st.write('Selamat datang di aplikasi manajemen aktivitas mahasiswa.')
    st.write('Data aktivitas akan tersimpan otomatis.')


def halaman_tambah():
    """Halaman Tambah Aktivitas"""
    st.header('📝 Tambah Aktivitas')

    nama = st.text_input('Nama Aktivitas')
    kategori = st.selectbox('Kategori', ['Kuliah', 'Organisasi', 'Tugas', 'Lainnya'])
    tanggal = st.date_input('Tanggal', min_value=datetime.date.today())
    status = st.radio('Status', ['Belum Selesai', 'Selesai'])

    if st.button('Simpan Aktivitas'):
        if nama == '':
            st.error('Nama aktivitas tidak boleh kosong')
        else:
            match status:
                case 'Selesai':
                    tambah_aktivitas(nama, kategori, tanggal, 'Selesai')
                case 'Belum Selesai':
                    tambah_aktivitas(nama, kategori, tanggal, 'Belum Selesai')
            st.success('Aktivitas berhasil disimpan')


def halaman_daftar():
    """Halaman Daftar Aktivitas (Edit & Hapus)"""
    st.header('📋 Daftar Aktivitas')

    if len(st.session_state.aktivitas_list) == 0:
        st.warning('Belum ada aktivitas')
        return

    for i, act in enumerate(st.session_state.aktivitas_list):
        with st.expander(f"{act['nama']} ({act['status']})"):
            # FORM EDIT
            nama_baru = st.text_input('Nama Aktivitas', act['nama'], key=f'nama_{i}')
            kategori_baru = st.selectbox(
                'Kategori',
                ['Kuliah', 'Organisasi', 'Tugas', 'Lainnya'],
                index=['Kuliah', 'Organisasi', 'Tugas', 'Lainnya'].index(act['kategori']),
                key=f'kat_{i}'
            )
            tanggal_baru = st.date_input(
                'Tanggal',
                datetime.date.fromisoformat(act['tanggal']),
                key=f'tgl_{i}'
            )
            status_baru = st.radio(
                'Status',
                ['Belum Selesai', 'Selesai'],
                index=0 if act['status'] == 'Belum Selesai' else 1,
                key=f'status_{i}'
            )

            col1, col2 = st.columns(2)

            # BUTTON UPDATE
            with col1:
                if st.button('💾 Simpan Perubahan', key=f'simpan_{i}'):
                    st.session_state.aktivitas_list[i] = {
                        'nama': nama_baru,
                        'kategori': kategori_baru,
                        'tanggal': str(tanggal_baru),
                        'status': status_baru
                    }
                    save_data(st.session_state.aktivitas_list)
                    st.success('Aktivitas berhasil diperbarui')
                    st.experimental_rerun()

            # BUTTON HAPUS
            with col2:
                if st.button('🗑️ Hapus Aktivitas', key=f'hapus_{i}'):
                    st.session_state.aktivitas_list.pop(i)
                    save_data(st.session_state.aktivitas_list)
                    st.warning('Aktivitas dihapus')
                    st.experimental_rerun()



def halaman_statistik():
    """Halaman Statistik"""
    st.header('📊 Statistik Aktivitas')
    selesai, belum = hitung_statistik()
    st.write(f'✅ Aktivitas Selesai : {selesai}')
    st.write(f'⏳ Aktivitas Belum Selesai : {belum}')

    if selesai > belum:
        st.info('Kamu sudah cukup produktif 👍')
    else:
        st.warning('Ayo selesaikan aktivitasmu 💪')

# ==========================
# Konfigurasi Halaman
# ==========================
st.set_page_config(
    page_title='Manajemen Aktivitas Mahasiswa',
    page_icon='📚',
    layout='centered'
)

st.title('📚 Aplikasi Manajemen Aktivitas Mahasiswa')

# ==========================
# Navigasi (4 Halaman)
# ==========================
menu = st.sidebar.selectbox(
    'Menu Navigasi',
    ['🏠 Beranda', '📝 Tambah Aktivitas', '📋 Daftar Aktivitas', '📊 Statistik']
)

# ==========================
# Halaman 1: Beranda
# ==========================
if menu == '🏠 Beranda':
    st.header('🏠 Beranda')
    st.write('Selamat datang di aplikasi manajemen aktivitas mahasiswa.')
    st.write('Data aktivitas akan tersimpan otomatis.')

# ==========================
# Halaman 2: Tambah Aktivitas
# ==========================
elif menu == '📝 Tambah Aktivitas':
    st.header('📝 Tambah Aktivitas')

    nama = st.text_input('Nama Aktivitas')
    kategori = st.selectbox('Kategori', ['Kuliah', 'Organisasi', 'Tugas', 'Lainnya'])
    tanggal = st.date_input('Tanggal', min_value=datetime.date.today())
    status = st.radio('Status', ['Belum Selesai', 'Selesai'])

    if st.button('Simpan Aktivitas'):
        if nama == '':
            st.error('Nama aktivitas tidak boleh kosong')
        else:
            match status:
                case 'Selesai':
                    tambah_aktivitas(nama, kategori, tanggal, 'Selesai')
                case 'Belum Selesai':
                    tambah_aktivitas(nama, kategori, tanggal, 'Belum Selesai')

            st.success('Aktivitas berhasil disimpan')

# ==========================
# Halaman 3: Daftar Aktivitas
# ==========================
elif menu == '📋 Daftar Aktivitas':
    st.header('📋 Daftar Aktivitas')
    tampilkan_aktivitas()

# ==========================
# Halaman 4: Statistik
# ==========================
elif menu == '📊 Statistik':
    st.header('📊 Statistik Aktivitas')

    selesai, belum = hitung_statistik()

    st.write(f'✅ Aktivitas Selesai : {selesai}')
    st.write(f'⏳ Aktivitas Belum Selesai : {belum}')

    if selesai > belum:
        st.info('Kamu sudah cukup produktif 👍')
    else:
        st.warning('Ayo selesaikan aktivitasmu 💪')

