import io
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import fitz  # PyMuPDF

app = Flask(__name__)
CORS(app)

# ==========================================
# ALAT 1: PDF TO TEXT (Yang sudah berhasil)
# ==========================================
@app.route('/api/extract-text', methods=['POST'])
def extract_text():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Tidak ada file yang diunggah'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Nama file kosong'}), 400

        pdf_bytes = file.read()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        
        text_chunks = []
        for page in doc:
            teks_halaman = page.get_text("text")
            if isinstance(teks_halaman, str):
                text_chunks.append(teks_halaman)
            
        doc.close()

        extracted_text = "\n".join(text_chunks)

        if not extracted_text.strip():
            return jsonify({'error': 'Tidak ada teks yang bisa diekstrak dari dokumen ini.'}), 400

        return jsonify({'success': True, 'text': extracted_text})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==========================================
# ALAT 2: PDF COMPRESSOR (Baru)
# ==========================================
@app.route('/api/compress-pdf', methods=['POST'])
def compress_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Tidak ada file yang diunggah'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Nama file kosong'}), 400

        pdf_bytes = file.read()
        
        # Buka dokumen PDF
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        
        # Kompresi PDF menggunakan parameter bawaan PyMuPDF:
        # garbage=4 (menghapus objek tidak terpakai/duplikat)
        # deflate=True (mengompresi stream data)
        compressed_bytes = doc.tobytes(garbage=4, deflate=True, clean=True)
        doc.close()

        # Kirim balik file PDF yang sudah dikompresi ke Next.js
        return send_file(
            io.BytesIO(compressed_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name='compressed.pdf'
        )

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(port=5001, debug=True)