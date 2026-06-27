import { useState, useEffect } from 'react';
import ParticleBg from './components/ParticleBg';
import Workspace from './components/Workspace';

const HISTORY_KEY = "summaai_history_v1";

export default function App() {
    const [theme, setTheme] = useState(localStorage.getItem('summaai_theme') || 'dark');
    const [activePage, setActivePage] = useState('home');
    const [history, setHistory] = useState([]);
    const [viewingResult, setViewingResult] = useState(null); // State untuk membuka kembali riwayat

    // Inisialisasi Tema dan Load History dari LocalStorage
    useEffect(() => {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('summaai_theme', theme);
        
        const savedHistory = localStorage.getItem(HISTORY_KEY);
        if (savedHistory) {
            try { setHistory(JSON.parse(savedHistory)); } catch (e) { console.error(e); }
        }
    }, [theme]);

    const toggleTheme = () => setTheme(theme === 'dark' ? 'light' : 'dark');

    // Menerima data sukses dari Workspace dan menyimpannya ke Riwayat
    const handleProcessComplete = (results, ratio) => {
        const successfulFiles = results.filter(item => item.status === "success").map(item => item.nama_file);
        const title = successfulFiles.length > 0 ? successfulFiles.join(", ") : "Batch dokumen";
        
        const newEntry = {
            id: Date.now().toString(),
            createdAt: new Date().toISOString(),
            ratio,
            title,
            results
        };
        
        const updatedHistory = [newEntry, ...history].slice(0, 20); // Simpan max 20
        setHistory(updatedHistory);
        localStorage.setItem(HISTORY_KEY, JSON.stringify(updatedHistory));
    };

    // Logika membuka dan menghapus riwayat
    const openHistory = (entry) => {
        setViewingResult(entry);
        setActivePage('home'); // Kembali ke beranda untuk melihat hasil
    };

    const deleteHistory = (id) => {
        const filtered = history.filter(item => item.id !== id);
        setHistory(filtered);
        localStorage.setItem(HISTORY_KEY, JSON.stringify(filtered));
    };

    const iconSun = <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth="1.5" stroke="currentColor" style={{ width: '22px', height: '22px' }}><path strokeLinecap="round" strokeLinejoin="round" d="M12 3v2.25m6.364.386-1.591 1.591M21 12h-2.25m-.386 6.364-1.591-1.591M12 18.75V21m-4.773-4.227-1.591 1.591M5.25 12H3m4.227-4.773L5.636 5.636M15.75 12a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0Z" /></svg>;
    const iconMoon = <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth="1.5" stroke="currentColor" style={{ width: '22px', height: '22px' }}><path strokeLinecap="round" strokeLinejoin="round" d="M21.752 15.002A9.72 9.72 0 0 1 18 15.75c-5.385 0-9.75-4.365-9.75-9.75 0-1.33.266-2.597.748-3.752A9.753 9.753 0 0 0 3 11.25C3 16.635 7.365 21 12.75 21a9.753 9.753 0 0 0 9.002-5.998Z" /></svg>;

    return (
        <>
            <ParticleBg />
            <div className="page-shell">
                <header className="top-nav">
                    <div className="brand-wrap">
                        <div className="brand-name">SummaAI</div>
                    </div>
                    <nav className="top-links">
                        <a href="#" className={`nav-item ${activePage === 'home' ? 'active' : ''}`} onClick={(e) => { e.preventDefault(); setActivePage('home'); setViewingResult(null); }}>Beranda</a>
                        <a href="#" className={`nav-item ${activePage === 'history' ? 'active' : ''}`} onClick={(e) => { e.preventDefault(); setActivePage('history'); }}>Riwayat</a>
                        <a href="#" className={`nav-item ${activePage === 'stats' ? 'active' : ''}`} onClick={(e) => { e.preventDefault(); setActivePage('stats'); }}>Statistik</a>
                        <button className="btn-theme-svg" onClick={toggleTheme} title="Ubah Tema">
                            {theme === 'dark' ? iconSun : iconMoon}
                        </button>
                    </nav>
                    <button className="btn-new-chat" onClick={() => { setActivePage('home'); setViewingResult(null); }}>Ringkasan Baru</button>
                </header>

                <main className="main-container">
                    {/* HALAMAN BERANDA */}
                    {activePage === 'home' && !viewingResult && (
                        <>
                            <section className="hero-section">
                                <h1 className="hero-title">Smart Document Summarization</h1>
                                <p className="hero-subtitle">Ringkas dokumen panjang menjadi insight singkat dan action items yang siap dieksekusi.</p>
                            </section>
                            <Workspace onProcessComplete={handleProcessComplete} />
                        </>
                    )}

                    {/* TAMPILAN JIKA MEMBUKA DARI RIWAYAT */}
                    {activePage === 'home' && viewingResult && (
                        <section className="workspace-content">
                            <div className="output-container" style={{ marginTop: '20px' }}>
                                <div className="output-header-tabs">
                                    <div className="tab-item active">Riwayat Analisis: {viewingResult.title}</div>
                                </div>
                                {viewingResult.results.map((res, idx) => (
                                    <div key={idx} className="result-split-view" style={{ marginBottom: '16px' }}>
                                        <div className="panel-box">
                                            <div className="panel-title">Hasil Ringkasan: {res.nama_file}</div>
                                            <div className="summary-body">{res.hasil_ringkasan_final}</div>
                                        </div>
                                        <div className="panel-box">
                                            <div className="panel-title">Rencana Tindak Lanjut</div>
                                            <ul className="action-list">
                                                {(res.action_items || []).map((item, i) => (
                                                    <li key={i} className="action-node">
                                                        <input type="checkbox" className="action-checkbox" />
                                                        <span>{item}</span>
                                                    </li>
                                                ))}
                                            </ul>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </section>
                    )}

                    {/* HALAMAN RIWAYAT */}
                    {activePage === 'history' && (
                        <section className="workspace-content">
                            <div className="stats-header">
                                <h2>Riwayat Proses</h2>
                                <p>Daftar ringkasan yang pernah diproses di browser ini.</p>
                            </div>
                            <div className="panel-box">
                                <div className="history-list">
                                    {history.length === 0 ? (
                                        <div className="history-item-subtitle">Belum ada riwayat proses.</div>
                                    ) : (
                                        history.map(entry => (
                                            <div key={entry.id} className="history-item-row">
                                                <div className="history-item-meta">
                                                    <div className="history-item-title">{entry.title}</div>
                                                    <div className="history-item-subtitle">{new Date(entry.createdAt).toLocaleString("id-ID")} | Rasio {entry.ratio}%</div>
                                                </div>
                                                <div className="history-item-actions">
                                                    <button className="history-btn" onClick={() => openHistory(entry)}>Buka</button>
                                                    <button className="history-btn" onClick={() => deleteHistory(entry.id)}>Hapus</button>
                                                </div>
                                            </div>
                                        ))
                                    )}
                                </div>
                            </div>
                        </section>
                    )}

                    {/* HALAMAN STATISTIK (Disederhanakan sementara) */}
                    {activePage === 'stats' && (
                        <section className="workspace-content">
                            <div className="stats-header">
                                <h2>Statistik Akurasi Model</h2>
                                <p>Audit tingkat kesesuaian ringkasan terhadap dokumen sumber.</p>
                            </div>
                            <div className="stats-dashboard-grid">
                                <div className="panel-box empty-state">
                                    <p>Data analitik audit akan muncul setelah dokumen diproses.</p>
                                </div>
                            </div>
                        </section>
                    )}
                </main>
            </div>
        </>
    );
}