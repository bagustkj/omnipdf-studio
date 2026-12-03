import os
import io
import zipfile
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from PIL import Image, ImageOps
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from pypdf import PdfWriter, PdfReader

base_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(base_dir, 'templates')

app = Flask(__name__, template_folder=template_dir)
app.secret_key = "omnipdf-secret-key-super-safe"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/convert-image', methods=['POST'])
def convert_image():
    files = request.files.getlist('images')
    if not files or files[0].filename == '':
        flash('Pilih minimal satu gambar!', 'danger')
        return redirect(url_for('index'))

    image_list = []
    for file in files:
        if file and file.filename != '':
            try:
                img = Image.open(file.stream)
                img = ImageOps.exif_transpose(img)
                if img.mode in ("RGBA", "P"):
                    bg = Image.new("RGB", img.size, (255, 255, 255))
                    bg.paste(img, mask=img.split()[3] if img.mode == "RGBA" else None)
                    img = bg
                elif img.mode != "RGB":
                    img = img.convert("RGB")
                image_list.append(img)
            except Exception:
                continue

    if not image_list:
        flash('Gagal mengolah gambar!', 'danger')
        return redirect(url_for('index'))

    pdf_buffer = io.BytesIO()
    image_list[0].save(pdf_buffer, format='PDF', save_all=True, append_images=image_list[1:])
    pdf_buffer.seek(0)
    return send_file(pdf_buffer, as_attachment=True, download_name='OmniPDF_Images.pdf', mimetype='application/pdf')

@app.route('/convert-text', methods=['POST'])
def convert_text():
    text_content = request.form.get('text_content', '').strip()
    uploaded_file = request.files.get('text_file')

    if uploaded_file and uploaded_file.filename != '':
        text_content = uploaded_file.read().decode('utf-8', errors='ignore')

    if not text_content:
        flash('Masukkan teks atau upload file TXT!', 'danger')
        return redirect(url_for('index'))

    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    style = ParagraphStyle('Custom', parent=styles['Normal'], fontSize=11, leading=16)

    story = []
    for line in text_content.split('\n'):
        if line.strip():
            clean_text = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            story.append(Paragraph(clean_text, style))
        else:
            story.append(Spacer(1, 10))

    doc.build(story)
    pdf_buffer.seek(0)
    return send_file(pdf_buffer, as_attachment=True, download_name='OmniPDF_Document.pdf', mimetype='application/pdf')

@app.route('/merge-pdf', methods=['POST'])
def merge_pdf():
    files = request.files.getlist('pdf_files')
    if not files or len(files) < 2 or files[0].filename == '':
        flash('Pilih minimal 2 file PDF!', 'danger')
        return redirect(url_for('index'))

    merger = PdfWriter()
    count = 0
    for file in files:
        if file and file.filename.lower().endswith('.pdf'):
            merger.append(file)
            count += 1

    if count < 2:
        flash('Minimal 2 file PDF valid!', 'danger')
        return redirect(url_for('index'))

    pdf_buffer = io.BytesIO()
    merger.write(pdf_buffer)
    merger.close()
    pdf_buffer.seek(0)
    return send_file(pdf_buffer, as_attachment=True, download_name='OmniPDF_Merged.pdf', mimetype='application/pdf')

@app.route('/split-pdf', methods=['POST'])
def split_pdf():
    file = request.files.get('pdf_file')
    if not file or not file.filename.lower().endswith('.pdf'):
        flash('Pilih file PDF yang valid!', 'danger')
        return redirect(url_for('index'))

    reader = PdfReader(file)
    if len(reader.pages) < 2:
        flash('File PDF minimal harus 2 halaman!', 'danger')
        return redirect(url_for('index'))

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for i, page in enumerate(reader.pages):
            writer = PdfWriter()
            writer.add_page(page)
            page_buffer = io.BytesIO()
            writer.write(page_buffer)
            page_buffer.seek(0)
            zip_file.writestr(f"Halaman_{i+1}.pdf", page_buffer.getvalue())

    zip_buffer.seek(0)
    return send_file(zip_buffer, as_attachment=True, download_name='OmniPDF_Split.zip', mimetype='application/zip')

@app.route('/protect-pdf', methods=['POST'])
def protect_pdf():
    file = request.files.get('pdf_file')
    password = request.form.get('password', '').strip()

    if not file or not password or not file.filename.lower().endswith('.pdf'):
        flash('Pilih file PDF dan isi password!', 'danger')
        return redirect(url_for('index'))

    reader = PdfReader(file)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    writer.encrypt(user_password=password, owner_password=password)
    pdf_buffer = io.BytesIO()
    writer.write(pdf_buffer)
    writer.close()
    pdf_buffer.seek(0)
    return send_file(pdf_buffer, as_attachment=True, download_name='OmniPDF_Protected.pdf', mimetype='application/pdf')

@app.route('/watermark-pdf', methods=['POST'])
def watermark_pdf():
    file = request.files.get('pdf_file')
    text = request.form.get('watermark_text', 'CONFIDENTIAL').strip()

    if not file or not file.filename.lower().endswith('.pdf'):
        flash('Pilih file PDF yang valid!', 'danger')
        return redirect(url_for('index'))

    reader = PdfReader(file)
    writer = PdfWriter()

    for page in reader.pages:
        w = float(page.mediabox.width)
        h = float(page.mediabox.height)

        wm_buffer = io.BytesIO()
        c = canvas.Canvas(wm_buffer, pagesize=(w, h))
        c.setFont("Helvetica-Bold", 36)
        c.setFillColor(colors.gray, alpha=0.3)
        c.saveState()
        c.translate(w / 2, h / 2)
        c.rotate(45)
        c.drawCentredString(0, 0, text)
        c.restoreState()
        c.save()

        wm_buffer.seek(0)
        wm_reader = PdfReader(wm_buffer)
        page.merge_page(wm_reader.pages[0])
        writer.add_page(page)

    pdf_buffer = io.BytesIO()
    writer.write(pdf_buffer)
    writer.close()
    pdf_buffer.seek(0)
    return send_file(pdf_buffer, as_attachment=True, download_name='OmniPDF_Watermarked.pdf', mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True)
