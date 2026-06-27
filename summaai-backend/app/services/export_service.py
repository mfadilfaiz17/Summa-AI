import os
import datetime
from io import BytesIO

# ==============================================================================
# IMPORT LIBRARY WORD (DOCX)
# ==============================================================================
from docx import Document as DocxDocument
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ==============================================================================
# IMPORT LIBRARY PDF (REPORTLAB)
# ==============================================================================
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


# ==============================================================================
# 1. EXPORT KE WORD / DOCX (UTAMA UNTUK SUMMA-AI)
# ==============================================================================
def _set_cell_bg(cell, hex_color):
    """Fungsi helper internal untuk mewarnai background tabel Word"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def _tambah_garis_bawah(paragraph, warna='1F497D'):
    """Fungsi helper internal untuk menambah garis bawah kustom di Word"""
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    btm = OxmlElement('w:bottom')
    btm.set(qn('w:val'), 'single')
    btm.set(qn('w:sz'), '6')
    btm.set(qn('w:space'), '1')
    btm.set(qn('w:color'), warna)
    pBdr.append(btm)
    pPr.append(pBdr)


def simpan_ke_docx(ringkasan: str, actions: list, stats: dict, nama_file_sumber: str, path_output_docx: str) -> str:
    """
    Membuat laporan Word yang rapi, berisi metrik, ringkasan, dan action items.
    Fungsi ini dipanggil oleh rute /pipeline/batch.
    """
    doc = DocxDocument()

    # Setting Margin Halaman
    for section in doc.sections:
        section.top_margin    = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin   = Cm(3.0)
        section.right_margin  = Cm(2.5)

    # Header Utama
    h_judul = doc.add_heading('SUMMA-AI', level=0)
    h_judul.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h_judul.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    h_judul.runs[0].font.size = Pt(22)

    sub = doc.add_paragraph('Laporan Analisis & Ringkasan Dokumen Otomatis')
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.runs[0].font.color.rgb = RGBColor(0x70, 0x70, 0x70)
    sub.runs[0].font.size = Pt(11)
    sub.runs[0].italic = True
    doc.add_paragraph()

    # Tabel Informasi Dokumen
    tgl = datetime.datetime.now().strftime('%d %B %Y, %H:%M')
    info_rows = [
        ('File Sumber',    nama_file_sumber),
        ('Mode Ringkasan', stats.get('mode', '-')),
        ('Kata Asli',      f"{stats.get('kata_asli', 0):,} kata"),
        ('Kata Ringkasan', f"{stats.get('kata_ringkasan', 0):,} kata  ({stats.get('rasio_aktual', 0)}% dari asli)"),
        ('Tanggal',        tgl),
    ]
    
    tbl = doc.add_table(rows=len(info_rows), cols=2)
    tbl.style = 'Table Grid'
    for i, (label, value) in enumerate(info_rows):
        row = tbl.rows[i]
        c0, c1 = row.cells[0], row.cells[1]
        _set_cell_bg(c0, 'D9E2F3')
        r0 = c0.paragraphs[0].add_run(label)
        r0.bold = True
        r0.font.size = Pt(10)
        c1.paragraphs[0].add_run(str(value)).font.size = Pt(10)
    doc.add_paragraph()

    # Bagian Ringkasan
    h_r = doc.add_heading('RINGKASAN EKSEKUTIF', level=1)
    h_r.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    _tambah_garis_bawah(h_r)
    p_r = doc.add_paragraph(ringkasan)
    p_r.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_r.runs[0].font.size = Pt(11)
    p_r.paragraph_format.space_after = Pt(12)
    doc.add_paragraph()

    # Bagian Action Items
    if actions:
        h_a = doc.add_heading('RENCANA TINDAK LANJUT (ACTION ITEMS)', level=1)
        h_a.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
        _tambah_garis_bawah(h_a)
        for action in actions:
            p_act = doc.add_paragraph(style='List Number')
            p_act.add_run(action).font.size = Pt(11)
            p_act.paragraph_format.space_after = Pt(4)

    # Footer
    doc.add_paragraph()
    fp = doc.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_f = fp.add_run(f'Dokumen ini di-generate secara otomatis oleh Model mT5 | {tgl}')
    run_f.font.size = Pt(9)
    run_f.font.color.rgb = RGBColor(0xAA, 0xAA, 0xAA)
    run_f.italic = True

    # Simpan File
    os.makedirs(os.path.dirname(os.path.abspath(path_output_docx)), exist_ok=True)
    doc.save(path_output_docx)
    return path_output_docx


# ==============================================================================
# 2. EXPORT KE PDF (OPSIONAL / LEGACY)
# ==============================================================================
def create_summary_pdf(filename: str, ratio: int, summary: str) -> BytesIO:
    """
    Fungsi lama untuk membuat PDF sederhana.
    Dipertahankan jika suatu saat dibutuhkan untuk export cepat ke memori.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
    content = []

    content.append(Paragraph("Document Summary", styles["Title"]))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f"Source File: {filename}", styles["Normal"]))
    content.append(Paragraph(f"Ratio: {ratio}%", styles["Normal"]))
    content.append(Spacer(1, 12))
    content.append(Paragraph(summary, styles["BodyText"]))

    doc.build(content)
    buffer.seek(0)
    
    return buffer