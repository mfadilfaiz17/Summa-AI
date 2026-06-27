import { useState, useRef } from 'react';

export default function Workspace({ onProcessComplete }) {
    const [files, setFiles] = useState([]);
    const [ratio, setRatio] = useState(50);
    const [isLoading, setIsLoading] = useState(false);
    const [results, setResults] = useState([]);
    const [isDragOver, setIsDragOver] = useState(false);
    
    const fileInputRef = useRef(null);
    const API_BASE = localStorage.getItem("summaai_api_base") || import.meta.env.VITE_API_URL || "https://backend-summaai-production.up.railway.app";

    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragOver(true);
    };

    const handleDragLeave = () => setIsDragOver(false);

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragOver(false);
        if (e.dataTransfer.files?.length) {
            setFiles(prev => [...prev, ...Array.from(e.dataTransfer.files)]);
        }
    };

    const handleFileSelect = (e) => {
        if (e.target.files?.length) {
            setFiles(prev => [...prev, ...Array.from(e.target.files)]);
        }
    };

    const removeFile = (indexToRemove) => {
        setFiles(files.filter((_, index) => index !== indexToRemove));
    };

    const handleSubmit = async () => {
        if (files.length === 0) {
            alert("Silakan masukkan file dokumen terlebih dahulu.");
            return;
        }

        setIsLoading(true);
        setResults([]);

        const formData = new FormData();
        files.forEach((file) => formData.append("files", file));
        formData.append("rasio_ringkas", ratio);

        try {
            const response = await fetch(`${API_BASE}/api/pipeline/batch`, {
                method: "POST",
                body: formData
            });

            if (!response.ok) throw new Error("Gagal memproses dari server.");
            
            const data = await response.json();
            if (data.status === "success") {
                setResults(data.results);
                if (onProcessComplete) onProcessComplete(data.results, ratio);
            }
        } catch (error) {
            console.error("Error Backend:", error);
            alert("Backend FastAPI belum terhubung. Pastikan URL sudah aktif dan dalam mode Public.");
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <section className="workspace-content">
            {/* AREA UPLOAD */}
            <div className="input-box-container">
                <div 
                    className="file-upload-zone" 
                    style={{ borderColor: isDragOver ? 'var(--upload-border-hover, #9f86ff)' : '' }}
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                    onDrop={handleDrop}
                    onClick={() => fileInputRef.current?.click()}
                >
                    <svg className="upload-icon-svg" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth="1.5" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M9 3.75H6.912a2.25 2.25 0 0 0-2.15 1.588L2.35 13.177a2.25 2.25 0 0 0-.1.661V18a2.25 2.25 0 0 0 2.25 2.25h15A2.25 2.25 0 0 0 21.75 18v-4.162c0-.224-.034-.447-.1-.661L19.24 5.338a2.25 2.25 0 0 0-2.15-1.588H15M2.25 13.5h3.86a2.25 2.25 0 0 1 2.012 1.244l.256.512a2.25 2.25 0 0 0 2.013 1.244h3.218a2.25 2.25 0 0 0 2.013-1.244l.256-.512a2.25 2.25 0 0 1 2.013-1.244h3.859M12 3v8.25m0 0-3-3m3 3 3-3" />
                    </svg>
                    <div className="upload-title">Upload Dokumen</div>
                    <div className="upload-text">Geser dan lepaskan file ke sini atau <strong>klik untuk memilih file</strong></div>
                    <input type="file" ref={fileInputRef} onChange={handleFileSelect} multiple style={{ display: "none" }} accept=".pdf,.png,.jpg,.jpeg,.txt,.docx,.pptx" />
                    <div className="upload-hint">Format: PDF, DOCX dan TXT</div>
                </div>

                {/* DAFTAR ANTREAN FILE */}
                {files.length > 0 && (
                    <div className="file-queue">
                        {files.map((file, index) => {
                            const ext = file.name.includes(".") ? file.name.split(".").pop().toUpperCase() : "FILE";
                            return (
                                <div key={index} className="file-chip">
                                    <div className="file-chip-info">
                                        <span className="file-type-badge">{ext}</span>
                                        <span className="file-name-text">{file.name}</span>
                                    </div>
                                    <button className="remove-file-btn" onClick={(e) => { e.stopPropagation(); removeFile(index); }}>&times;</button>
                                </div>
                            );
                        })}
                    </div>
                )}

                {/* SLIDER RASIO */}
                <div className="ratio-box">
                    <div className="ratio-header">
                        <label htmlFor="ratio-input">Rasio Ringkas</label>
                        <span id="ratio-value">{ratio}%</span>
                    </div>
                    <input type="range" id="ratio-input" min="20" max="80" step="5" value={ratio} onChange={(e) => setRatio(e.target.value)} />
                    <div className="ratio-hint">Semakin kecil rasio, ringkasan semakin pendek.</div>
                </div>

                {/* TOMBOL SUBMIT */}
                <div className="control-row">
                    <div className="helper-text-info">
                        Sistem memindai dokumen, merangkum isi, menyusun action items, lalu menyiapkan laporan Word.
                    </div>
                    <button className="btn-submit-pipeline" onClick={handleSubmit} disabled={isLoading}>
                        {isLoading ? 'Memproses...' : 'Mulai Proses'}
                    </button>
                </div>
            </div>

            {/* INDIKATOR LOADING */}
            {isLoading && (
                <div className="loading-indicator">
                    <div className="spinner"></div>
                    <p>Sedang memproses dokumen dengan model AI, mohon tunggu...</p>
                </div>
            )}

            {/* AREA HASIL OUTPUT */}
            {results.length > 0 && !isLoading && (
                <div className="output-container">
                    <div className="output-header-tabs">
                        <div className="tab-item active">Hasil Analisis Dokumen</div>
                    </div>
                    <div>
                        {results.map((res, idx) => (
                            <div key={idx} className="result-split-view" style={{ marginBottom: '16px' }}>
                                {res.status !== "success" ? (
                                    <div className="panel-box" style={{ gridColumn: 'span 2', borderColor: '#7F1D1D', background: '#1F1112' }}>
                                        <div className="panel-title" style={{ color: '#FCA5A5' }}>Gagal Memproses: {res.nama_file}</div>
                                        <div className="summary-body" style={{ color: '#FCA5A5' }}>{res.hasil_ringkasan_final}</div>
                                    </div>
                                ) : (
                                    <>
                                        <div className="panel-box">
                                            <div className="panel-title">Hasil Ringkasan: {res.nama_file}</div>
                                            <div className="summary-body">{res.hasil_ringkasan_final}</div>
                                            {res.download_url && (
                                                <div style={{ marginTop: '12px' }}>
                                                    <a href={res.download_url} target="_blank" rel="noopener noreferrer" style={{ display: 'inline-block', background: '#1D4ED8', color: '#fff', textDecoration: 'none', padding: '8px 12px', borderRadius: '6px', fontSize: '12px', fontWeight: 600 }}>Unduh Laporan Word</a>
                                                </div>
                                            )}
                                        </div>
                                        <div className="panel-box">
                                            <div className="panel-title">Rencana Tindak Lanjut</div>
                                            <ul className="action-list">
                                                {res.action_items && res.action_items.length > 0 ? (
                                                    res.action_items.map((item, i) => (
                                                        <li key={i} className="action-node">
                                                            <input type="checkbox" className="action-checkbox" />
                                                            <span>{item}</span>
                                                        </li>
                                                    ))
                                                ) : (
                                                    <li>Tidak ada tugas terdeteksi.</li>
                                                )}
                                            </ul>
                                        </div>
                                    </>
                                )}
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </section>
    );
}