<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Prism OS - Spatial Watermarking</title>
    
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    
    <!-- React & ReactDOM -->
    <script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
    
    <!-- Babel (for JSX) -->
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    
    <!-- Utilities: JSZip & FileSaver -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/FileSaver.js/2.0.5/FileSaver.min.js"></script>

    <style>
        body {
            background-color: #000;
            color: white;
            margin: 0;
            overflow: hidden;
        }
        
        /* Custom Scrollbar */
        .custom-scrollbar::-webkit-scrollbar { height: 0px; width: 0px; }
        
        /* iOS Slider Styling */
        .slider-thumb-ios::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 20px;
            height: 20px;
            background: #ffffff;
            border-radius: 50%;
            cursor: pointer;
            box-shadow: 0 0 10px rgba(255,255,255,0.5);
            transition: transform 0.1s;
        }
        .slider-thumb-ios::-webkit-slider-thumb:hover {
            transform: scale(1.2);
        }

        /* Ambient Animations */
        @keyframes blob {
            0% { transform: translate(0px, 0px) scale(1); }
            33% { transform: translate(30px, -50px) scale(1.1); }
            66% { transform: translate(-20px, 20px) scale(0.9); }
            100% { transform: translate(0px, 0px) scale(1); }
        }
        .animate-blob {
            animation: blob 7s infinite;
        }
    </style>
</head>
<body>
    <div id="root"></div>

    <script type="text/babel">
        const { useState, useRef, useEffect, useCallback } = React;
        
        // --- Icon System (Internal Definition to avoid CDN errors) ---
        const Icon = ({ children, ...props }) => (
            <svg 
                xmlns="http://www.w3.org/2000/svg" 
                width="24" height="24" 
                viewBox="0 0 24 24" 
                fill="none" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round" 
                {...props}
            >
                {children}
            </svg>
        );

        // Manually defined Lucide icons to ensure stability without external script dependencies
        const lucideReact = {
            Upload: (props) => <Icon {...props}><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></Icon>,
            Download: (props) => <Icon {...props}><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></Icon>,
            Image: (props) => <Icon {...props}><rect width="18" height="18" x="3" y="3" rx="2" ry="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/></Icon>,
            Type: (props) => <Icon {...props}><polyline points="4 7 4 4 20 4 20 7"/><line x1="9" x2="15" y1="20" y2="20"/><line x1="12" x2="12" y1="4" y2="20"/></Icon>,
            Grid: (props) => <Icon {...props}><rect width="18" height="18" x="3" y="3" rx="2" ry="2"/><line x1="3" x2="21" y1="9" y2="9"/><line x1="3" x2="21" y1="15" y2="15"/><line x1="9" x2="9" y1="3" y2="21"/><line x1="15" x2="15" y1="3" y2="21"/></Icon>,
            Move: (props) => <Icon {...props}><polyline points="5 9 2 12 5 15"/><polyline points="9 5 12 2 15 5"/><polyline points="15 19 12 22 9 19"/><polyline points="19 9 22 12 19 15"/><line x1="2" x2="22" y1="12" y2="12"/><line x1="12" x2="12" y1="2" y2="22"/></Icon>,
            RotateCw: (props) => <Icon {...props}><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/></Icon>,
            Settings: (props) => <Icon {...props}><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.47a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/></Icon>,
            X: (props) => <Icon {...props}><path d="M18 6 6 18"/><path d="m6 6 12 12"/></Icon>,
            Plus: (props) => <Icon {...props}><path d="M5 12h14"/><path d="M12 5v14"/></Icon>,
            Layers: (props) => <Icon {...props}><path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></Icon>,
            ImagePlus: (props) => <Icon {...props}><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7"/><line x1="16" x2="22" y1="5" y2="5"/><line x1="19" x2="19" y1="2" y2="8"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/></Icon>,
            Loader2: (props) => <Icon {...props}><path d="M21 12a9 9 0 1 1-6.219-8.56"/></Icon>,
            ShieldAlert: (props) => <Icon {...props}><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/></Icon>,
            Globe: (props) => <Icon {...props}><circle cx="12" cy="12" r="10"/><line x1="2" x2="22" y1="12" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></Icon>,
            Palette: (props) => <Icon {...props}><circle cx="13.5" cy="6.5" r=".5"/><circle cx="17.5" cy="10.5" r=".5"/><circle cx="8.5" cy="7.5" r=".5"/><circle cx="6.5" cy="12.5" r=".5"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/></Icon>,
            Check: (props) => <Icon {...props}><polyline points="20 6 9 17 4 12"/></Icon>,
            ChevronDown: (props) => <Icon {...props}><path d="m6 9 6 6 6-6"/></Icon>,
            Sparkles: (props) => <Icon {...props}><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L12 3Z"/><path d="M5 3v4"/><path d="M9 5H3"/><path d="M21 19v4"/><path d="M23 21h-6"/></Icon>
        };
        
        // Destructure icons from local object
        const { 
            Upload, Download, Image: ImageIcon, Type, Grid, Move, RotateCw, 
            Settings, X, Plus, Layers, ImagePlus, Loader2, ShieldAlert, 
            Globe, Palette, Check, ChevronDown, Sparkles 
        } = lucideReact;

        // --- Translations ---
        const translations = {
            'zh-CN': {
                title: 'Prism OS',
                subtitle: '空间水印计算',
                uploadBtn: '导入影像',
                exportBtn: '渲染导出',
                processing: '计算中',
                tabContent: '内容',
                tabStyle: '形态',
                tabLayout: '空间',
                tabExport: '输出',
                typeText: '文字',
                typeImage: '图腾',
                textLabel: '水印文本',
                colorLabel: '色调',
                uploadPlaceholder: '上传透明 PNG',
                opacity: '通透度',
                scale: '缩放',
                rotate: '旋角',
                modeGrid: '矩阵',
                modeSingle: '定点',
                gapX: 'X轴间距',
                gapY: 'Y轴间距',
                posX: 'X轴坐标',
                posY: 'Y轴坐标',
                interferenceTitle: '量子干扰',
                interferenceLabel: '启用量子噪点',
                interferenceDesc: '注入高维波纹与随机粒子，构建不可逆的版权护盾。',
                resizeMode: '重塑尺寸',
                resizeOriginal: '原始维度',
                resizeMultiplier: '倍率重构',
                resizeFixed: '定宽重构',
                author: '设计师_灿烂',
                authorSub: '(全网同名)',
                noImage: '空白视界',
                noImageDesc: '请载入影像数据',
                loadingLibs: '系统装载...',
                remove: '移除'
            },
            'zh-TW': {
                title: 'Prism OS',
                subtitle: '空間水印計算',
                uploadBtn: '導入影像',
                exportBtn: '渲染導出',
                processing: '計算中',
                tabContent: '內容',
                tabStyle: '形態',
                tabLayout: '空間',
                tabExport: '輸出',
                typeText: '文字',
                typeImage: '圖騰',
                textLabel: '水印文本',
                colorLabel: '色調',
                uploadPlaceholder: '上傳透明 PNG',
                opacity: '通透度',
                scale: '縮放',
                rotate: '旋角',
                modeGrid: '矩陣',
                modeSingle: '定點',
                gapX: 'X軸間距',
                gapY: 'Y軸間距',
                posX: 'X軸座標',
                posY: 'Y軸座標',
                interferenceTitle: '量子干擾',
                interferenceLabel: '啟用量子噪點',
                interferenceDesc: '注入高維波紋與隨機粒子，構建不可逆的版權護盾。',
                resizeMode: '重塑尺寸',
                resizeOriginal: '原始維度',
                resizeMultiplier: '倍率重構',
                resizeFixed: '定寬重構',
                author: '设计师_灿烂',
                authorSub: '(全网同名)',
                noImage: '空白視界',
                noImageDesc: '請載入影像數據',
                loadingLibs: '系統裝載...',
                remove: '移除'
            },
            'en': {
                title: 'Prism OS',
                subtitle: 'Spatial Watermarking',
                uploadBtn: 'Import Assets',
                exportBtn: 'Render Output',
                processing: 'Computing',
                tabContent: 'Content',
                tabStyle: 'Form',
                tabLayout: 'Space',
                tabExport: 'Output',
                typeText: 'Text',
                typeImage: 'Glyph',
                textLabel: 'Content',
                colorLabel: 'Tint',
                uploadPlaceholder: 'Drop PNG',
                opacity: 'Alpha',
                scale: 'Scale',
                rotate: 'Angle',
                modeGrid: 'Matrix',
                modeSingle: 'Point',
                gapX: 'Gap X',
                gapY: 'Gap Y',
                posX: 'Pos X',
                posY: 'Pos Y',
                interferenceTitle: 'Quantum Shield',
                interferenceLabel: 'Active Shield',
                interferenceDesc: 'Injects high-dimensional waves and particles.',
                resizeMode: 'Reshape',
                resizeOriginal: 'Original',
                resizeMultiplier: 'Multiplier',
                resizeFixed: 'Fixed Width',
                author: '设计师_灿烂',
                authorSub: '(全网同名)',
                noImage: 'Void',
                noImageDesc: 'Load visual data',
                loadingLibs: 'Loading...',
                remove: 'Remove'
            },
            'ja': {
                title: 'Prism OS',
                subtitle: '空間透かし計算',
                uploadBtn: '画像導入',
                exportBtn: 'レンダリング',
                processing: '計算中',
                tabContent: '内容',
                tabStyle: '形態',
                tabLayout: '空間',
                tabExport: '出力',
                typeText: '文字',
                typeImage: '紋章',
                textLabel: 'テキスト',
                colorLabel: '色調',
                uploadPlaceholder: 'PNGをアップロード',
                opacity: '透明度',
                scale: '倍率',
                rotate: '角度',
                modeGrid: 'マトリックス',
                modeSingle: 'ポイント',
                gapX: '間隔 X',
                gapY: '間隔 Y',
                posX: '位置 X',
                posY: '位置 Y',
                interferenceTitle: '量子シールド',
                interferenceLabel: 'シールド展開',
                interferenceDesc: '高次元の波紋と粒子を注入し、除去を防ぎます。',
                resizeMode: '再形成',
                resizeOriginal: 'オリジナル',
                resizeMultiplier: '倍率',
                resizeFixed: '固定幅',
                author: '设计师_灿烂',
                authorSub: '(全网同名)',
                noImage: '視界なし',
                noImageDesc: 'データをロードしてください',
                loadingLibs: '起動中...',
                remove: '削除'
            },
            'ko': {
                title: 'Prism OS',
                subtitle: '공간 워터마킹',
                uploadBtn: '자산 가져오기',
                exportBtn: '렌더링',
                processing: '계산 중',
                tabContent: '콘텐츠',
                tabStyle: '형태',
                tabLayout: '공간',
                tabExport: '출력',
                typeText: '텍스트',
                typeImage: '글리프',
                textLabel: '내용',
                colorLabel: '색조',
                uploadPlaceholder: 'PNG 업로드',
                opacity: '투명도',
                scale: '비율',
                rotate: '각도',
                modeGrid: '매트릭스',
                modeSingle: '포인트',
                gapX: '간격 X',
                gapY: '간격 Y',
                posX: '위치 X',
                posY: '위치 Y',
                interferenceTitle: '양자 방어',
                interferenceLabel: '방어 활성화',
                interferenceDesc: '제거가 불가능한 고차원 파동 입자를 주입합니다.',
                resizeMode: '재구성',
                resizeOriginal: '원본',
                resizeMultiplier: '배율',
                resizeFixed: '고정 너비',
                author: '设计师_灿烂',
                authorSub: '(全网同名)',
                noImage: '데이터 없음',
                noImageDesc: '시각 데이터를 로드하세요',
                loadingLibs: '로딩 중...',
                remove: '삭제'
            }
        };

        // --- Main Component ---
        function WatermarkApp() {
            // Global State
            const [lang, setLang] = useState('zh-CN');
            const [isLangOpen, setIsLangOpen] = useState(false);
            const t = translations[lang];

            // App State
            const [images, setImages] = useState([]);
            const [selectedImageId, setSelectedImageId] = useState(null);
            const [isProcessing, setIsProcessing] = useState(false);
            const [progress, setProgress] = useState(0);
            const [libsLoaded, setLibsLoaded] = useState(false);
            const [activeTab, setActiveTab] = useState('content');

            // Settings State
            const [wmSettings, setWmSettings] = useState({
                type: 'text',
                text: 'PRISM // OS', 
                imageSrc: null,
                opacity: 0.4, 
                rotate: -30,
                scale: 1, 
                color: '#ffffff', 
                mode: 'grid',
                gapX: 120, 
                gapY: 120,
                posX: 50,
                posY: 50,
                enableInterference: false, 
            });

            const [exportSettings, setExportSettings] = useState({
                resizeMode: 'original',
                multiplier: 1,
                fixedWidth: 1920,
                format: 'image/jpeg',
                quality: 0.9,
            });

            // Refs
            const canvasRef = useRef(null);
            const watermarkImgRef = useRef(null);

            // --- Check for Libs ---
            useEffect(() => {
                const checkLibs = () => {
                    if (window.JSZip && window.saveAs) {
                        setLibsLoaded(true);
                    } else {
                        setTimeout(checkLibs, 500);
                    }
                };
                checkLibs();
            }, []);

            // --- Helpers ---
            useEffect(() => {
                if (wmSettings.type === 'image' && wmSettings.imageSrc) {
                    const img = new Image();
                    img.src = wmSettings.imageSrc;
                    img.onload = () => {
                        watermarkImgRef.current = img;
                        drawPreview(); 
                    };
                } else {
                    watermarkImgRef.current = null;
                    drawPreview();
                }
            }, [wmSettings.type, wmSettings.imageSrc]);

            const handleImageUpload = (e) => {
                if (e.target.files && e.target.files.length > 0) {
                    const newImages = [];
                    Array.from(e.target.files).forEach((file) => {
                        const url = URL.createObjectURL(file);
                        const img = new Image();
                        img.onload = () => {
                            newImages.push({
                                file,
                                id: Math.random().toString(36).substr(2, 9),
                                previewUrl: url,
                                originalWidth: img.width,
                                originalHeight: img.height,
                            });
                            if (newImages.length === e.target.files.length) {
                                setImages((prev) => {
                                    const updated = [...prev, ...newImages];
                                    if (!selectedImageId && updated.length > 0) {
                                        setSelectedImageId(updated[0].id);
                                    }
                                    return updated;
                                });
                            }
                        };
                        img.src = url;
                    });
                }
            };

            const handleWatermarkUpload = (e) => {
                if (e.target.files && e.target.files[0]) {
                    const file = e.target.files[0];
                    const url = URL.createObjectURL(file);
                    setWmSettings({ ...wmSettings, type: 'image', imageSrc: url });
                }
            };

            // --- Drawing Logic ---
            const drawWatermarkOnContext = (ctx, width, height, settings) => {
                const { type, text, opacity, rotate, scale, color, mode, gapX, gapY, posX, posY, enableInterference } = settings;

                ctx.save();
                ctx.globalAlpha = opacity;

                const baseSize = Math.max(width, height) * 0.05 * scale; 
                
                let drawFn;
                let itemWidth = 0;
                let itemHeight = 0;

                const drawComplexInterference = (w, h) => {
                    if (!enableInterference) return;

                    const padding = Math.max(w, h) * 0.3;
                    const fullW = w + padding;
                    const fullH = h + padding;

                    ctx.save();
                    ctx.lineWidth = 1; 
                    ctx.strokeStyle = color;
                    
                    // Guilloche-like Waves
                    ctx.globalAlpha = opacity * 0.5;
                    ctx.beginPath();
                    for (let i = 0; i < 4; i++) {
                        for (let lx = -fullW/2; lx < fullW/2; lx += 4) {
                            const ly = Math.sin((lx + i * 40) * 0.1) * (h * 0.6); 
                            if (lx === -fullW/2) ctx.moveTo(lx, ly);
                            else ctx.lineTo(lx, ly);
                        }
                    }
                    ctx.stroke();

                    // Micro-text noise
                    ctx.globalAlpha = opacity * 0.8;
                    ctx.fillStyle = color;
                    for(let i=0; i<60; i++) {
                        const rx = (Math.random() - 0.5) * fullW;
                        const ry = (Math.random() - 0.5) * fullH;
                        ctx.fillRect(rx, ry, Math.random() * 2, Math.random() * 2); 
                    }
                    
                    // Hexagonal frame simulation
                    ctx.globalAlpha = opacity * 0.9;
                    const cLen = 10;
                    ctx.beginPath();
                    ctx.moveTo(-w/2, -h/2 + cLen); ctx.lineTo(-w/2, -h/2); ctx.lineTo(-w/2 + cLen, -h/2); // TL
                    ctx.moveTo(w/2 - cLen, -h/2); ctx.lineTo(w/2, -h/2); ctx.lineTo(w/2, -h/2 + cLen); // TR
                    ctx.moveTo(w/2, h/2 - cLen); ctx.lineTo(w/2, h/2); ctx.lineTo(w/2 - cLen, h/2); // BR
                    ctx.moveTo(-w/2 + cLen, h/2); ctx.lineTo(-w/2, h/2); ctx.lineTo(-w/2, h/2 - cLen); // BL
                    ctx.stroke();

                    ctx.restore();
                };

                if (type === 'text') {
                    const fontSize = Math.max(12, baseSize); 
                    ctx.font = `300 ${fontSize}px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`;
                    ctx.fillStyle = color;
                    ctx.textBaseline = 'middle';
                    ctx.textAlign = 'center';
                    const metrics = ctx.measureText(text);
                    itemWidth = metrics.width;
                    itemHeight = fontSize;

                    drawFn = (x, y) => {
                        ctx.save();
                        ctx.translate(x, y);
                        ctx.rotate((rotate * Math.PI) / 180);
                        ctx.fillText(text, 0, 0);
                        drawComplexInterference(itemWidth, itemHeight);
                        ctx.restore();
                    };
                } else {
                    const img = watermarkImgRef.current;
                    if (!img) {
                        ctx.restore();
                        return;
                    }
                    const aspectRatio = img.width / img.height;
                    itemHeight = baseSize * 4; 
                    itemWidth = itemHeight * aspectRatio;

                    drawFn = (x, y) => {
                        ctx.save();
                        ctx.translate(x, y);
                        ctx.rotate((rotate * Math.PI) / 180);
                        ctx.drawImage(img, -itemWidth / 2, -itemHeight / 2, itemWidth, itemHeight);
                        drawComplexInterference(itemWidth, itemHeight);
                        ctx.restore();
                    };
                }

                if (mode === 'single') {
                    const x = (width * posX) / 100;
                    const y = (height * posY) / 100;
                    drawFn(x, y);
                } else {
                    const spacingX = itemWidth + gapX;
                    const spacingY = itemHeight + gapY;
                    const safeSpacingX = Math.max(spacingX, 10); 
                    const safeSpacingY = Math.max(spacingY, 10);
                    const diag = Math.sqrt(width * width + height * height);
                    
                    for (let y = -diag; y < diag * 1.5; y += safeSpacingY) {
                        for (let x = -diag; x < diag * 1.5; x += safeSpacingX) {
                            drawFn(x, y);
                        }
                    }
                }
                ctx.restore();
            };

            const drawPreview = useCallback(() => {
                const canvas = canvasRef.current;
                if (!canvas || !selectedImageId) return;

                const imgData = images.find((i) => i.id === selectedImageId);
                if (!imgData) return;

                const ctx = canvas.getContext('2d');
                if (!ctx) return;

                const img = new Image();
                img.src = imgData.previewUrl;
                img.onload = () => {
                    const maxPreviewDim = 1200;
                    let w = imgData.originalWidth;
                    let h = imgData.originalHeight;
                    if (w > maxPreviewDim || h > maxPreviewDim) {
                        const ratio = w / h;
                        if (w > h) { w = maxPreviewDim; h = w / ratio; }
                        else { h = maxPreviewDim; w = h * ratio; }
                    }
                    canvas.width = w;
                    canvas.height = h;
                    ctx.clearRect(0, 0, w, h);
                    ctx.drawImage(img, 0, 0, w, h);
                    drawWatermarkOnContext(ctx, w, h, wmSettings);
                };
            }, [images, selectedImageId, wmSettings]);

            useEffect(() => {
                drawPreview();
            }, [drawPreview]);

            const handleExport = async () => {
                if (images.length === 0 || !window.JSZip || !window.saveAs) return;
                setIsProcessing(true);
                setProgress(0);

                const zip = new window.JSZip();
                const folder = zip.folder("Prism_Output");

                for (let i = 0; i < images.length; i++) {
                    const imgData = images[i];
                    let targetW = imgData.originalWidth;
                    let targetH = imgData.originalHeight;

                    if (exportSettings.resizeMode === 'multiplier') {
                        targetW = targetW * exportSettings.multiplier;
                        targetH = targetH * exportSettings.multiplier;
                    } else if (exportSettings.resizeMode === 'fixedWidth') {
                        const ratio = targetW / targetH;
                        targetW = exportSettings.fixedWidth;
                        targetH = targetW / ratio;
                    }

                    const offCanvas = document.createElement('canvas');
                    offCanvas.width = targetW;
                    offCanvas.height = targetH;
                    const ctx = offCanvas.getContext('2d');

                    if (ctx) {
                        await new Promise((resolve, reject) => {
                            const tempImg = new Image();
                            tempImg.src = imgData.previewUrl;
                            tempImg.onload = () => {
                                ctx.imageSmoothingEnabled = true;
                                ctx.imageSmoothingQuality = 'high';
                                ctx.drawImage(tempImg, 0, 0, targetW, targetH);
                                drawWatermarkOnContext(ctx, targetW, targetH, wmSettings);
                                
                                offCanvas.toBlob((blob) => {
                                    if (blob) {
                                        const ext = exportSettings.format === 'image/png' ? '.png' : '.jpg';
                                        let fileName = imgData.file.name;
                                        const lastDot = fileName.lastIndexOf('.');
                                        if(lastDot !== -1) fileName = fileName.substring(0, lastDot);
                                        folder.file(`${fileName}_prism${ext}`, blob);
                                    }
                                    resolve();
                                }, exportSettings.format, exportSettings.quality);
                            };
                            tempImg.onerror = reject;
                        });
                    }
                    setProgress(Math.round(((i + 1) / images.length) * 100));
                }

                const content = await zip.generateAsync({ type: "blob" });
                window.saveAs(content, "Prism_Output.zip");
                setIsProcessing(false);
            };

            const removeImage = (e, id) => {
                e.stopPropagation();
                setImages(prev => {
                    const newData = prev.filter(img => img.id !== id);
                    if (selectedImageId === id) {
                        setSelectedImageId(newData.length > 0 ? newData[0].id : null);
                    }
                    return newData;
                });
            };

            // --- Components ---
            const GlassPanel = ({ children, className = "" }) => (
                <div className={`bg-white/5 backdrop-blur-3xl border border-white/10 shadow-[0_8px_32px_0_rgba(0,0,0,0.36)] ${className}`}>
                    {children}
                </div>
            );

            const ControlGroup = ({ title, children }) => (
                <div className="space-y-4 mb-8">
                    <h3 className="text-[10px] font-semibold text-white/40 uppercase tracking-[0.2em] px-1 font-sans">{title}</h3>
                    <div className="space-y-4">
                        {children}
                    </div>
                </div>
            );

            const IOSSlider = ({ label, value, min, max, step = 1, onChange, suffix = '' }) => (
                <div className="group">
                    <div className="flex justify-between text-xs font-medium mb-3">
                        <span className="text-white/70 font-sans tracking-wide">{label}</span>
                        <span className="text-white font-mono tabular-nums opacity-80">{value}{suffix}</span>
                    </div>
                    <input 
                        type="range" min={min} max={max} step={step}
                        value={value}
                        onChange={onChange}
                        className="w-full h-1.5 bg-white/10 rounded-full appearance-none cursor-pointer focus:outline-none slider-thumb-ios"
                    />
                </div>
            );

            const IOSTab = ({ id, label, icon: Icon }) => (
                <button
                    onClick={() => setActiveTab(id)}
                    className={`relative flex items-center justify-center py-2 px-4 rounded-full transition-all duration-500 ease-out
                    ${activeTab === id 
                        ? 'text-black bg-white shadow-[0_0_20px_rgba(255,255,255,0.3)] font-semibold' 
                        : 'text-white/40 hover:text-white hover:bg-white/5'}`}
                >
                    <Icon className="w-4 h-4 mr-2" strokeWidth={2.5} />
                    <span className="text-xs tracking-wide">{label}</span>
                </button>
            );

            // --- Render ---
            return (
                <div className="flex h-screen bg-black font-sans overflow-hidden text-white selection:bg-white selection:text-black">
                    
                    {/* Background Ambience */}
                    <div className="fixed inset-0 z-0 pointer-events-none">
                        <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-purple-900/30 rounded-full blur-[120px] animate-pulse duration-[10s]"></div>
                        <div className="absolute bottom-[-20%] right-[-10%] w-[50%] h-[50%] bg-blue-900/20 rounded-full blur-[120px] animate-pulse duration-[15s]"></div>
                        <div className="absolute top-[40%] left-[40%] w-[30%] h-[30%] bg-indigo-500/10 rounded-full blur-[100px] animate-blob"></div>
                    </div>

                    {/* LEFT SIDEBAR */}
                    <div className="w-[420px] flex flex-col z-20 h-full p-6">
                        <GlassPanel className="h-full rounded-[2.5rem] flex flex-col overflow-hidden ring-1 ring-white/10">
                            
                            {/* Header */}
                            <div className="px-8 py-8 border-b border-white/5">
                                <div className="flex justify-between items-start">
                                    <div>
                                        <h1 className="text-3xl font-thin tracking-tighter text-white flex items-center gap-3">
                                            <span className="bg-clip-text text-transparent bg-gradient-to-r from-white via-white to-white/50">{t.title}</span>
                                            <span className="text-[10px] px-2 py-0.5 rounded-full border border-white/20 text-white/50 tracking-widest font-mono">v26.0</span>
                                        </h1>
                                        <p className="text-xs text-white/30 font-light tracking-widest mt-2 uppercase">{t.subtitle}</p>
                                    </div>

                                    {/* Language Switcher */}
                                    <div className="relative">
                                        <button 
                                            onClick={() => setIsLangOpen(!isLangOpen)}
                                            className="w-8 h-8 rounded-full bg-white/5 flex items-center justify-center hover:bg-white/10 transition-colors ring-1 ring-white/10 text-white/70">
                                            <Globe className="w-4 h-4" />
                                        </button>
                                        {isLangOpen && (
                                            <div className="absolute right-0 top-10 w-32 bg-[#1a1a1a] border border-white/10 rounded-2xl overflow-hidden shadow-2xl z-50 backdrop-blur-xl">
                                                {['zh-CN', 'zh-TW', 'en', 'ja', 'ko'].map((l) => (
                                                    <button 
                                                        key={l}
                                                        onClick={() => { setLang(l); setIsLangOpen(false); }}
                                                        className={`w-full text-left px-4 py-3 text-[10px] hover:bg-white/10 transition-colors uppercase tracking-wider ${lang === l ? 'text-white font-bold bg-white/5' : 'text-white/50'}`}
                                                    >
                                                        {l === 'zh-CN' ? 'CN' : l === 'zh-TW' ? 'HK/TW' : l === 'en' ? 'EN' : l === 'ja' ? 'JP' : 'KR'}
                                                    </button>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            </div>

                            {/* Tabs */}
                            <div className="px-6 py-4">
                                <div className="flex justify-between bg-black/20 p-1.5 rounded-full border border-white/5 backdrop-blur-md">
                                    <IOSTab id="content" label={t.tabContent} icon={Layers} />
                                    <IOSTab id="style" label={t.tabStyle} icon={Palette} />
                                    <IOSTab id="layout" label={t.tabLayout} icon={Grid} />
                                    <IOSTab id="export" label={t.tabExport} icon={Download} />
                                </div>
                            </div>

                            {/* Settings Scroll Area */}
                            <div className="flex-1 overflow-y-auto custom-scrollbar px-8 py-4 space-y-8">
                                {activeTab === 'content' && (
                                    <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
                                        <ControlGroup title={t.textLabel}>
                                            <div className="grid grid-cols-2 gap-3 mb-4">
                                                <button 
                                                    onClick={() => setWmSettings({...wmSettings, type: 'text'})}
                                                    className={`h-24 rounded-2xl border transition-all duration-300 flex flex-col items-center justify-center gap-2
                                                    ${wmSettings.type === 'text' 
                                                        ? 'bg-white text-black border-transparent shadow-[0_0_30px_rgba(255,255,255,0.2)]' 
                                                        : 'bg-white/5 text-white/40 border-white/5 hover:bg-white/10 hover:text-white'}`}>
                                                    <Type className="w-6 h-6" />
                                                    <span className="text-xs font-medium tracking-wide">{t.typeText}</span>
                                                </button>
                                                <button 
                                                    onClick={() => setWmSettings({...wmSettings, type: 'image'})}
                                                    className={`h-24 rounded-2xl border transition-all duration-300 flex flex-col items-center justify-center gap-2
                                                    ${wmSettings.type === 'image' 
                                                        ? 'bg-white text-black border-transparent shadow-[0_0_30px_rgba(255,255,255,0.2)]' 
                                                        : 'bg-white/5 text-white/40 border-white/5 hover:bg-white/10 hover:text-white'}`}>
                                                    <ImagePlus className="w-6 h-6" />
                                                    <span className="text-xs font-medium tracking-wide">{t.typeImage}</span>
                                                </button>
                                            </div>

                                            {wmSettings.type === 'text' ? (
                                                <div className="space-y-4">
                                                    <input 
                                                        type="text" 
                                                        value={wmSettings.text} 
                                                        onChange={(e) => setWmSettings({...wmSettings, text: e.target.value})}
                                                        className="w-full bg-white/5 border border-white/10 rounded-2xl px-4 py-4 text-sm text-white focus:bg-white/10 focus:border-white/30 outline-none transition-all placeholder-white/20 font-light"
                                                        placeholder="Enter text..."
                                                    />
                                                    <div className="flex items-center justify-between bg-white/5 rounded-2xl p-2 pr-4 border border-white/5">
                                                        <div className="flex items-center gap-3">
                                                            <div className="w-10 h-10 rounded-xl overflow-hidden relative border border-white/10 shadow-inner">
                                                                <input 
                                                                    type="color" 
                                                                    value={wmSettings.color}
                                                                    onChange={(e) => setWmSettings({...wmSettings, color: e.target.value})}
                                                                    className="absolute -top-2 -left-2 w-16 h-16 cursor-pointer" 
                                                                />
                                                            </div>
                                                            <span className="text-xs text-white/60">{wmSettings.color.toUpperCase()}</span>
                                                        </div>
                                                        <span className="text-[10px] text-white/30 uppercase tracking-wider">{t.colorLabel}</span>
                                                    </div>
                                                </div>
                                            ) : (
                                                <label className="block w-full h-32 border border-dashed border-white/20 rounded-3xl flex flex-col items-center justify-center hover:bg-white/5 hover:border-white/40 cursor-pointer transition-all group">
                                                    <input type="file" accept="image/png,image/jpeg" onChange={handleWatermarkUpload} className="hidden" />
                                                    {wmSettings.imageSrc ? (
                                                        <img src={wmSettings.imageSrc} className="h-16 object-contain opacity-80 group-hover:opacity-100 transition-opacity" />
                                                    ) : (
                                                        <>
                                                            <Upload className="w-6 h-6 text-white/30 mb-2 group-hover:text-white group-hover:scale-110 transition-all" />
                                                            <span className="text-xs text-white/30 group-hover:text-white">{t.uploadPlaceholder}</span>
                                                        </>
                                                    )}
                                                </label>
                                            )}
                                        </ControlGroup>

                                        <div className="p-5 rounded-3xl bg-gradient-to-br from-indigo-500/10 to-purple-500/10 border border-white/10 relative overflow-hidden group">
                                            <div className="absolute top-0 right-0 p-4 opacity-50">
                                                <ShieldAlert className={`w-5 h-5 ${wmSettings.enableInterference ? 'text-white' : 'text-white/20'}`} />
                                            </div>
                                            <h4 className="text-xs font-bold text-white mb-2 tracking-wide">{t.interferenceTitle}</h4>
                                            <p className="text-[10px] text-white/50 leading-relaxed mb-4 pr-8">{t.interferenceDesc}</p>
                                            
                                            <label className="flex items-center cursor-pointer">
                                                <div className="relative">
                                                    <input type="checkbox" className="sr-only" checked={wmSettings.enableInterference} onChange={(e) => setWmSettings({...wmSettings, enableInterference: e.target.checked})} />
                                                    <div className={`block w-12 h-7 rounded-full transition-all duration-300 ${wmSettings.enableInterference ? 'bg-white shadow-[0_0_15px_rgba(255,255,255,0.4)]' : 'bg-white/10'}`}></div>
                                                    <div className={`dot absolute left-1 top-1 bg-black w-5 h-5 rounded-full transition-all duration-300 ${wmSettings.enableInterference ? 'transform translate-x-5' : 'bg-white/50'}`}></div>
                                                </div>
                                                <span className="ml-3 text-xs font-medium text-white/80">{t.interferenceLabel}</span>
                                            </label>
                                        </div>
                                    </div>
                                )}

                                {activeTab === 'style' && (
                                    <div className="animate-in fade-in slide-in-from-bottom-4 duration-500 space-y-2">
                                        <ControlGroup title={t.tabStyle}>
                                            <IOSSlider label={t.opacity} value={wmSettings.opacity} min={0.05} max={1} step={0.05} onChange={(e) => setWmSettings({...wmSettings, opacity: parseFloat(e.target.value)})} />
                                            <IOSSlider label={t.scale} value={wmSettings.scale} min={0.1} max={5} step={0.1} onChange={(e) => setWmSettings({...wmSettings, scale: parseFloat(e.target.value)})} suffix="x" />
                                            <IOSSlider label={t.rotate} value={wmSettings.rotate} min={-180} max={180} onChange={(e) => setWmSettings({...wmSettings, rotate: parseInt(e.target.value)})} suffix="°" />
                                        </ControlGroup>
                                    </div>
                                )}

                                {activeTab === 'layout' && (
                                    <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
                                        <ControlGroup title={t.tabLayout}>
                                            <div className="bg-white/5 p-1 rounded-2xl flex mb-6">
                                                <button 
                                                    onClick={() => setWmSettings({...wmSettings, mode: 'grid'})}
                                                    className={`flex-1 py-3 text-xs font-medium rounded-xl transition-all ${wmSettings.mode === 'grid' ? 'bg-white/20 text-white shadow-lg' : 'text-white/40 hover:text-white'}`}>
                                                    {t.modeGrid}
                                                </button>
                                                <button 
                                                    onClick={() => setWmSettings({...wmSettings, mode: 'single'})}
                                                    className={`flex-1 py-3 text-xs font-medium rounded-xl transition-all ${wmSettings.mode === 'single' ? 'bg-white/20 text-white shadow-lg' : 'text-white/40 hover:text-white'}`}>
                                                    {t.modeSingle}
                                                </button>
                                            </div>
                                            
                                            {wmSettings.mode === 'grid' ? (
                                                <>
                                                    <IOSSlider label={t.gapX} value={wmSettings.gapX} min={0} max={500} onChange={(e) => setWmSettings({...wmSettings, gapX: parseInt(e.target.value)})} suffix="px" />
                                                    <IOSSlider label={t.gapY} value={wmSettings.gapY} min={0} max={500} onChange={(e) => setWmSettings({...wmSettings, gapY: parseInt(e.target.value)})} suffix="px" />
                                                </>
                                            ) : (
                                                <>
                                                    <IOSSlider label={t.posX} value={wmSettings.posX} min={0} max={100} onChange={(e) => setWmSettings({...wmSettings, posX: parseInt(e.target.value)})} suffix="%" />
                                                    <IOSSlider label={t.posY} value={wmSettings.posY} min={0} max={100} onChange={(e) => setWmSettings({...wmSettings, posY: parseInt(e.target.value)})} suffix="%" />
                                                </>
                                            )}
                                        </ControlGroup>
                                    </div>
                                )}

                                {activeTab === 'export' && (
                                    <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
                                        <ControlGroup title={t.resizeMode}>
                                            <div className="relative">
                                                <select 
                                                    className="w-full bg-white/5 border border-white/10 rounded-2xl px-4 py-3 text-xs text-white appearance-none outline-none focus:bg-white/10"
                                                    value={exportSettings.resizeMode}
                                                    onChange={(e) => setExportSettings({...exportSettings, resizeMode: e.target.value})}
                                                >
                                                    <option className="bg-[#222]" value="original">{t.resizeOriginal}</option>
                                                    <option className="bg-[#222]" value="multiplier">{t.resizeMultiplier}</option>
                                                    <option className="bg-[#222]" value="fixedWidth">{t.resizeFixed}</option>
                                                </select>
                                                <ChevronDown className="absolute right-4 top-3.5 w-4 h-4 text-white/30 pointer-events-none" />
                                            </div>
                                        </ControlGroup>

                                        {exportSettings.resizeMode === 'multiplier' && (
                                            <ControlGroup title="Factor">
                                                <IOSSlider label={t.resizeMultiplier} value={exportSettings.multiplier} min={0.1} max={5} step={0.1} onChange={(e) => setExportSettings({...exportSettings, multiplier: parseFloat(e.target.value)})} suffix="x" />
                                            </ControlGroup>
                                        )}
                                        {exportSettings.resizeMode === 'fixedWidth' && (
                                            <ControlGroup title="Width">
                                                <IOSSlider label={t.resizeFixed} value={exportSettings.fixedWidth} min={100} max={8000} step={100} onChange={(e) => setExportSettings({...exportSettings, fixedWidth: parseInt(e.target.value)})} suffix="px" />
                                            </ControlGroup>
                                        )}
                                    </div>
                                )}
                            </div>

                            {/* Footer */}
                            <div className="px-8 py-6 border-t border-white/5 bg-white/5 backdrop-blur-md">
                                <div className="flex gap-4 mb-4">
                                    <label className="flex-1 cursor-pointer group">
                                        <input type="file" multiple accept="image/*" onChange={handleImageUpload} className="hidden" />
                                        <div className="h-12 rounded-2xl border border-white/10 flex items-center justify-center text-xs font-semibold tracking-wider text-white hover:bg-white hover:text-black transition-all duration-300">
                                            <Plus className="w-4 h-4 mr-2" />
                                            {t.uploadBtn} <span className="ml-1 opacity-50">({images.length})</span>
                                        </div>
                                    </label>
                                </div>
                                <button 
                                    onClick={handleExport}
                                    disabled={images.length === 0 || isProcessing || !libsLoaded}
                                    className={`w-full h-14 rounded-2xl flex items-center justify-center text-sm font-bold tracking-widest uppercase transition-all duration-500 relative overflow-hidden
                                    ${images.length === 0 ? 'bg-white/5 text-white/20 cursor-not-allowed' : 'bg-white text-black hover:scale-[1.02] shadow-[0_0_40px_rgba(255,255,255,0.3)]'}`}
                                >
                                    {isProcessing ? (
                                        <span className="flex items-center gap-2">
                                            <Loader2 className="w-4 h-4 animate-spin" /> {progress}%
                                        </span>
                                    ) : (
                                        <span className="flex items-center gap-2 z-10">
                                            {t.exportBtn} <Sparkles className="w-4 h-4" />
                                        </span>
                                    )}
                                </button>
                                <div className="text-center mt-4 opacity-30 text-[9px] uppercase tracking-[0.2em] font-light hover:opacity-100 transition-opacity cursor-default">
                                    {t.author} {t.authorSub}
                                </div>
                            </div>
                        </GlassPanel>
                    </div>

                    {/* RIGHT: CANVAS VIEWPORT */}
                    <div className="flex-1 relative p-6 z-10 flex flex-col h-full overflow-hidden">
                        <div className="flex-1 rounded-[2.5rem] bg-white/5 border border-white/10 backdrop-blur-2xl flex flex-col relative overflow-hidden shadow-2xl">
                            <div className="flex-1 flex items-center justify-center relative overflow-hidden p-10">
                                <div className="absolute inset-0 opacity-[0.03]" 
                                    style={{ backgroundImage: 'linear-gradient(#fff 1px, transparent 1px), linear-gradient(90deg, #fff 1px, transparent 1px)', backgroundSize: '40px 40px' }}>
                                </div>

                                {images.length > 0 && selectedImageId ? (
                                    <div className="relative z-10 transition-transform duration-700 hover:scale-[1.01]">
                                        <canvas ref={canvasRef} className="max-w-full max-h-[70vh] rounded-lg shadow-[0_20px_60px_-15px_rgba(0,0,0,0.5)] border border-white/10" />
                                    </div>
                                ) : (
                                    <div className="text-center z-10 opacity-30 flex flex-col items-center">
                                        <div className="w-32 h-32 rounded-full border border-white/10 flex items-center justify-center mb-6 animate-pulse">
                                            <ImageIcon className="w-12 h-12" />
                                        </div>
                                        <h2 className="text-2xl font-thin tracking-[0.2em] uppercase">{t.noImage}</h2>
                                    </div>
                                )}
                            </div>

                            {/* Thumbnail Dock */}
                            {images.length > 0 && (
                                <div className="h-28 bg-black/40 backdrop-blur-xl border-t border-white/10 flex items-center px-8 gap-4 overflow-x-auto z-20 custom-scrollbar">
                                    {images.map((img) => (
                                        <div 
                                            key={img.id} 
                                            onClick={() => setSelectedImageId(img.id)}
                                            className={`relative w-16 h-16 flex-shrink-0 rounded-2xl overflow-hidden cursor-pointer transition-all duration-300 group
                                            ${selectedImageId === img.id ? 'ring-2 ring-white scale-110 opacity-100' : 'opacity-40 hover:opacity-100 hover:scale-105'}`}
                                        >
                                            <img src={img.previewUrl} className="w-full h-full object-cover" />
                                            <div className="absolute inset-0 bg-black/20 group-hover:bg-transparent transition-colors"></div>
                                            <button 
                                                onClick={(e) => removeImage(e, img.id)}
                                                className="absolute top-1 right-1 bg-black/50 text-white rounded-full p-1 opacity-0 group-hover:opacity-100 transition-opacity">
                                                <X className="w-3 h-3" />
                                            </button>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            );
        }

        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(<WatermarkApp />);
    </script>
</body>
</html>