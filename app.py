from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


# --- Bagian Fuzzy Logic (Kelayakan Beli Gadget Bekas) ---

def trimf(x, a, b, c):
    """Membership function segitiga."""
    if x <= a or x >= c:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a) if b != a else 1.0
    elif b < x < c:
        return (c - x) / (c - b) if c != b else 1.0
    return 0.0


def trapmf(x, a, b, c, d):
    """Membership function trapesium."""
    if x <= a:
        return 1.0 if a == b else 0.0
    elif x < b:
        return (x - a) / (b - a)
    elif x <= c:
        return 1.0
    elif x < d:
        return (d - x) / (d - c)
    else:
        return 1.0 if c == d else 0.0


def fuzzify_umur(val):
    """Hitung derajat keanggotaan untuk variabel umur (skala 0-10)."""
    return {
        'baru': trapmf(val, 0, 0, 2, 6),
        'menengah': trimf(val, 3, 5, 7),
        'tua': trapmf(val, 4, 8, 10, 10),
    }


def fuzzify_kondisi(val):
    """Hitung derajat keanggotaan untuk variabel kondisi fisik (skala 0-10)."""
    return {
        'lecet': trapmf(val, 0, 0, 2, 6),
        'mulus': trimf(val, 3, 5, 7),
        'seperti_baru': trapmf(val, 4, 8, 10, 10),
    }


def fuzzify_harga(val):
    """Hitung derajat keanggotaan untuk variabel harga (skala 0-10)."""
    return {
        'murah': trapmf(val, 0, 0, 2, 6),
        'standar': trimf(val, 3, 5, 7),
        'mahal': trapmf(val, 4, 8, 10, 10),
    }


def output_mf(label, x):
    """Membership function untuk output skor kelayakan (skala 0-100)."""
    if label == 'jangan_dibeli':
        return trapmf(x, 0, 0, 15, 45)
    elif label == 'pertimbangkan':
        return trimf(x, 20, 50, 80)
    elif label == 'sangat_layak':
        return trapmf(x, 55, 85, 100, 100)
    return 0.0


# Tabel aturan fuzzy: format (umur, kondisi, harga) -> kategori output
FUZZY_RULES = [
    ('baru', 'seperti_baru', 'murah', 'sangat_layak'),
    ('baru', 'seperti_baru', 'standar', 'sangat_layak'),
    ('baru', 'seperti_baru', 'mahal', 'pertimbangkan'),
    ('baru', 'mulus', 'murah', 'sangat_layak'),
    ('baru', 'mulus', 'standar', 'pertimbangkan'),
    ('baru', 'mulus', 'mahal', 'pertimbangkan'),
    ('baru', 'lecet', 'murah', 'pertimbangkan'),
    ('baru', 'lecet', 'standar', 'pertimbangkan'),
    ('baru', 'lecet', 'mahal', 'jangan_dibeli'),
    ('menengah', 'seperti_baru', 'murah', 'sangat_layak'),
    ('menengah', 'seperti_baru', 'standar', 'pertimbangkan'),
    ('menengah', 'seperti_baru', 'mahal', 'pertimbangkan'),
    ('menengah', 'mulus', 'murah', 'pertimbangkan'),
    ('menengah', 'mulus', 'standar', 'pertimbangkan'),
    ('menengah', 'mulus', 'mahal', 'jangan_dibeli'),
    ('menengah', 'lecet', 'murah', 'pertimbangkan'),
    ('menengah', 'lecet', 'standar', 'jangan_dibeli'),
    ('menengah', 'lecet', 'mahal', 'jangan_dibeli'),
    ('tua', 'seperti_baru', 'murah', 'pertimbangkan'),
    ('tua', 'seperti_baru', 'standar', 'pertimbangkan'),
    ('tua', 'seperti_baru', 'mahal', 'jangan_dibeli'),
    ('tua', 'mulus', 'murah', 'pertimbangkan'),
    ('tua', 'mulus', 'standar', 'jangan_dibeli'),
    ('tua', 'mulus', 'mahal', 'jangan_dibeli'),
    ('tua', 'lecet', 'murah', 'jangan_dibeli'),
    ('tua', 'lecet', 'standar', 'jangan_dibeli'),
    ('tua', 'lecet', 'mahal', 'jangan_dibeli'),
]


def fuzzy_inference(umur_val, kondisi_val, harga_val):
    """Proses inferensi Mamdani dan defuzzifikasi Centroid."""
    mu_umur = fuzzify_umur(umur_val)
    mu_kondisi = fuzzify_kondisi(kondisi_val)
    mu_harga = fuzzify_harga(harga_val)

    # Evaluasi aturan (AND = min)
    rule_strengths = {}
    for r_umur, r_kondisi, r_harga, r_output in FUZZY_RULES:
        strength = min(mu_umur[r_umur], mu_kondisi[r_kondisi], mu_harga[r_harga])
        if strength > 0:
            # Agregasi dengan max
            if r_output not in rule_strengths:
                rule_strengths[r_output] = strength
            else:
                rule_strengths[r_output] = max(rule_strengths[r_output], strength)

    # Defuzzifikasi Centroid
    steps = 200
    numerator = 0.0
    denominator = 0.0

    for i in range(steps + 1):
        x = (100.0 / steps) * i
        aggregated = 0.0
        for label, strength in rule_strengths.items():
            # Clipping
            clipped = min(strength, output_mf(label, x))
            aggregated = max(aggregated, clipped)
        numerator += x * aggregated
        denominator += aggregated

    if denominator == 0:
        score = 50.0
    else:
        score = numerator / denominator

    # Tentukan label hasil
    if score >= 65:
        label = 'Sangat Layak Dibeli'
        color = '#10b981'
    elif score >= 35:
        label = 'Pertimbangkan'
        color = '#f59e0b'
    else:
        label = 'Jangan Dibeli'
        color = '#ef4444'

    return {
        'score': round(score, 1),
        'label': label,
        'color': color,
        'membership': {
            'umur': mu_umur,
            'kondisi': mu_kondisi,
            'harga': mu_harga,
        },
        'rule_strengths': {k: round(v, 3) for k, v in rule_strengths.items()},
    }


# --- Bagian Sistem Pakar (Diagnosa Masalah Internet) ---

EXPERT_RULES = [
    {
        'conditions': ['lampu_merah', 'semua_perangkat'],
        'diagnosis': 'Gangguan dari ISP (Internet Service Provider)',
        'solutions': [
            'Hubungi Customer Service ISP Anda untuk melaporkan gangguan.',
            'Cek apakah ada info maintenance/gangguan di website atau media sosial ISP.',
            'Tunggu 15-30 menit, lalu restart router.',
        ],
        'priority': 1,
    },
    {
        'conditions': ['lampu_merah'],
        'exclude': ['semua_perangkat'],
        'diagnosis': 'Router bermasalah atau kabel longgar',
        'solutions': [
            'Cabut kabel power router, tunggu 30 detik, lalu pasang kembali.',
            'Periksa semua kabel (LAN, telepon, fiber) apakah terpasang dengan benar.',
            'Jika lampu tetap merah setelah restart, kemungkinan router rusak.',
        ],
        'priority': 2,
    },
    {
        'conditions': ['wifi_no_browse', 'bisa_ping'],
        'diagnosis': 'Masalah pada DNS (Domain Name System)',
        'solutions': [
            'Ganti DNS ke Google DNS: Primary 8.8.8.8, Secondary 8.8.4.4',
            'Atau gunakan Cloudflare DNS: Primary 1.1.1.1, Secondary 1.0.0.1',
            'Buka Command Prompt, ketik: ipconfig /flushdns lalu Enter.',
        ],
        'priority': 3,
    },
    {
        'conditions': ['wifi_no_browse', 'semua_perangkat'],
        'exclude': ['bisa_ping'],
        'diagnosis': 'Koneksi internet dari ISP terputus',
        'solutions': [
            'Restart router: cabut power, tunggu 30 detik, pasang kembali.',
            'Periksa apakah lampu indikator internet/WAN pada router menyala normal.',
            'Jika masih bermasalah setelah restart, hubungi ISP.',
        ],
        'priority': 4,
    },
    {
        'conditions': ['wifi_no_browse'],
        'exclude': ['semua_perangkat', 'bisa_ping'],
        'diagnosis': 'Masalah konfigurasi jaringan pada perangkat Anda',
        'solutions': [
            'Lupakan (forget) jaringan WiFi, lalu sambungkan ulang.',
            'Buka Command Prompt, ketik: netsh winsock reset lalu restart laptop.',
            'Nonaktifkan lalu aktifkan kembali adapter WiFi di Device Manager.',
        ],
        'priority': 5,
    },
    {
        'conditions': ['wifi_hilang', 'semua_perangkat'],
        'diagnosis': 'Router mati atau fitur WiFi dinonaktifkan',
        'solutions': [
            'Pastikan router menyala dan lampu power hidup.',
            'Cek apakah tombol WiFi pada router dalam posisi ON.',
            'Restart router dan tunggu 1-2 menit hingga WiFi aktif kembali.',
        ],
        'priority': 6,
    },
    {
        'conditions': ['wifi_hilang'],
        'exclude': ['semua_perangkat'],
        'diagnosis': 'WiFi adapter pada perangkat bermasalah',
        'solutions': [
            'Pastikan WiFi pada perangkat sudah diaktifkan (cek tombol fisik atau Fn+WiFi key).',
            'Buka Device Manager → Network Adapters → klik kanan WiFi adapter → Enable.',
            'Update driver WiFi adapter melalui Device Manager.',
        ],
        'priority': 7,
    },
    {
        'conditions': ['internet_lambat', 'semua_perangkat'],
        'diagnosis': 'Bandwidth penuh atau ada gangguan jaringan',
        'solutions': [
            'Kurangi jumlah perangkat yang terhubung ke WiFi.',
            'Cek apakah ada perangkat yang sedang download/streaming besar.',
            'Restart router untuk me-refresh koneksi.',
            'Hubungi ISP jika kecepatan jauh di bawah paket yang dibeli.',
        ],
        'priority': 8,
    },
    {
        'conditions': ['internet_lambat'],
        'exclude': ['semua_perangkat'],
        'diagnosis': 'Masalah performa pada perangkat Anda',
        'solutions': [
            'Tutup aplikasi/tab browser yang tidak digunakan.',
            'Scan perangkat dari malware/virus.',
            'Clear cache dan cookies browser.',
            'Coba gunakan browser lain untuk membandingkan.',
        ],
        'priority': 9,
    },
    {
        'conditions': ['sering_putus', 'semua_perangkat'],
        'diagnosis': 'Router overheat atau sinyal WiFi tidak stabil',
        'solutions': [
            'Matikan router selama 10 menit agar dingin, lalu nyalakan kembali.',
            'Pindahkan router ke lokasi yang lebih terbuka dan tinggi.',
            'Jauhkan router dari microwave, telepon nirkabel, atau perangkat elektronik lain.',
        ],
        'priority': 10,
    },
    {
        'conditions': ['sering_putus'],
        'exclude': ['semua_perangkat'],
        'diagnosis': 'Jarak terlalu jauh dari router atau ada interferensi',
        'solutions': [
            'Dekatkan perangkat ke router.',
            'Gunakan WiFi repeater/extender untuk memperluas jangkauan.',
            'Pastikan tidak ada dinding tebal atau benda logam antara perangkat dan router.',
        ],
        'priority': 11,
    },
    {
        'conditions': ['satu_web'],
        'diagnosis': 'Website/layanan tersebut sedang down atau diblokir',
        'solutions': [
            'Cek apakah website tersebut down melalui downdetector.com.',
            'Coba gunakan VPN untuk mengakses website.',
            'Coba buka website menggunakan data seluler untuk memastikan.',
            'Clear cache browser atau coba mode Incognito.',
        ],
        'priority': 12,
    },
]


def expert_diagnose(symptoms):
    """Evaluasi aturan secara forward chaining berdasarkan gejala yang dipilih."""
    results = []

    for rule in EXPERT_RULES:
        conditions_met = all(cond in symptoms for cond in rule['conditions'])
        excludes = rule.get('exclude', [])
        excludes_clear = not any(exc in symptoms for exc in excludes)

        if conditions_met and excludes_clear:
            results.append({
                'diagnosis': rule['diagnosis'],
                'solutions': rule['solutions'],
                'matched_conditions': rule['conditions'],
                'priority': rule['priority'],
            })

    results.sort(key=lambda r: r['priority'])

    if not results:
        results.append({
            'diagnosis': 'Tidak dapat menentukan masalah secara spesifik',
            'solutions': [
                'Restart router dan perangkat Anda.',
                'Periksa semua kabel jaringan.',
                'Coba sambungkan menggunakan kabel LAN langsung.',
                'Hubungi ISP jika masalah berlanjut.',
            ],
            'matched_conditions': [],
            'priority': 99,
        })

    return results


# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/fuzzy')
def fuzzy_page():
    return render_template('fuzzy.html')


@app.route('/expert')
def expert_page():
    return render_template('expert.html')


@app.route('/api/fuzzy', methods=['POST'])
def api_fuzzy():
    data = request.get_json()
    umur = float(data.get('umur', 5))
    kondisi = float(data.get('kondisi', 5))
    harga = float(data.get('harga', 5))

    # Batasi nilai input
    umur = max(0, min(10, umur))
    kondisi = max(0, min(10, kondisi))
    harga = max(0, min(10, harga))

    result = fuzzy_inference(umur, kondisi, harga)
    return jsonify(result)


@app.route('/api/expert', methods=['POST'])
def api_expert():
    data = request.get_json()
    symptoms = data.get('symptoms', [])
    results = expert_diagnose(symptoms)
    return jsonify({'results': results})


if __name__ == '__main__':
    app.run(debug=True, port=5001)
