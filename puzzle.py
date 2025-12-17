from flask import Flask, render_template_string, request, jsonify, send_file
from PIL import Image
import io
import base64
import random
import os

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Puzzle Oyunu</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }

        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
            max-width: 1200px;
            width: 100%;
        }

        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 30px;
            font-size: 2.5em;
        }

        .setup-panel {
            display: flex;
            flex-direction: column;
            gap: 20px;
            margin-bottom: 30px;
        }

        .upload-area {
            border: 3px dashed #667eea;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s;
            background: #f8f9ff;
        }

        .upload-area:hover {
            border-color: #764ba2;
            background: #f0f2ff;
        }

        .upload-area.dragover {
            border-color: #764ba2;
            background: #e8ebff;
        }

        #fileInput {
            display: none;
        }

        .upload-icon {
            font-size: 3em;
            color: #667eea;
            margin-bottom: 10px;
        }

        .preview-container {
            text-align: center;
            margin: 20px 0;
        }

        #imagePreview {
            max-width: 300px;
            max-height: 300px;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        }

        .controls {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }

        .control-group {
            display: flex;
            flex-direction: column;
            gap: 10px;
        }

        label {
            font-weight: 600;
            color: #333;
            font-size: 1.1em;
        }

        select, input[type="color"] {
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 1em;
            transition: border-color 0.3s;
        }

        select:focus, input[type="color"]:focus {
            outline: none;
            border-color: #667eea;
        }

        input[type="color"] {
            height: 50px;
            cursor: pointer;
        }

        .btn {
            padding: 15px 30px;
            border: none;
            border-radius: 8px;
            font-size: 1.1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            grid-column: 1 / -1;
            margin-top: 20px;
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
        }

        .btn-primary:disabled {
            background: #ccc;
            cursor: not-allowed;
            transform: none;
        }

        .game-area {
            display: none;
            margin-top: 30px;
        }

        .game-info {
            display: flex;
            justify-content: space-between;
            margin-bottom: 20px;
            padding: 15px;
            background: #f8f9ff;
            border-radius: 10px;
        }

        .info-item {
            text-align: center;
        }

        .info-label {
            font-size: 0.9em;
            color: #666;
            margin-bottom: 5px;
        }

        .info-value {
            font-size: 1.5em;
            font-weight: 700;
            color: #667eea;
        }

        #puzzleCanvas {
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            cursor: pointer;
            margin: 0 auto;
            display: block;
        }

        .game-controls {
            display: flex;
            gap: 15px;
            justify-content: center;
            margin-top: 20px;
        }

        .btn-secondary {
            background: #ff6b6b;
            color: white;
        }

        .btn-secondary:hover {
            background: #ee5a5a;
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(255, 107, 107, 0.4);
        }

        .btn-hint {
            background: #51cf66;
            color: white;
        }

        .btn-hint:hover {
            background: #40c057;
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(81, 207, 102, 0.4);
        }

        .success-message {
            text-align: center;
            padding: 20px;
            background: linear-gradient(135deg, #51cf66 0%, #37b24d 100%);
            color: white;
            border-radius: 10px;
            margin-top: 20px;
            font-size: 1.3em;
            font-weight: 600;
            display: none;
        }

        @media (max-width: 768px) {
            .container {
                padding: 20px;
            }

            h1 {
                font-size: 1.8em;
            }

            .controls {
                grid-template-columns: 1fr;
            }

            .game-info {
                flex-direction: column;
                gap: 10px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🧩 Puzzle Oyunu</h1>
        
        <div class="setup-panel" id="setupPanel">
            <div class="upload-area" id="uploadArea">
                <div class="upload-icon">📁</div>
                <h3>Görsel Yükle</h3>
                <p>Tıklayın veya görseli sürükleyip bırakın</p>
                <input type="file" id="fileInput" accept="image/*">
            </div>

            <div class="preview-container" id="previewContainer" style="display: none;">
                <img id="imagePreview" alt="Önizleme">
            </div>

            <div class="controls">
                <div class="control-group">
                    <label for="pieceCount">Parça Sayısı</label>
                    <select id="pieceCount">
                        <option value="20">20 Parça (Kolay)</option>
                        <option value="30" selected>30 Parça (Orta)</option>
                        <option value="50">50 Parça (Zor)</option>
                        <option value="100">100 Parça (Çok Zor)</option>
                        <option value="200">200 Parça (Uzman)</option>
                    </select>
                </div>

                <div class="control-group">
                    <label for="bgColor">Arka Plan Rengi</label>
                    <input type="color" id="bgColor" value="#2c3e50">
                </div>

                <button class="btn btn-primary" id="startBtn" disabled>
                    Oyunu Başlat
                </button>
            </div>
        </div>

        <div class="game-area" id="gameArea">
            <div class="game-info">
                <div class="info-item">
                    <div class="info-label">Hamle</div>
                    <div class="info-value" id="moveCount">0</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Süre</div>
                    <div class="info-value" id="timer">00:00</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Tamamlanan</div>
                    <div class="info-value" id="progress">0%</div>
                </div>
            </div>

            <canvas id="puzzleCanvas"></canvas>

            <div class="game-controls">
                <button class="btn btn-hint" id="hintBtn">💡 İpucu Göster</button>
                <button class="btn btn-secondary" id="resetBtn">🔄 Yeni Oyun</button>
            </div>

            <div class="success-message" id="successMessage">
                🎉 Tebrikler! Puzzle'ı tamamladınız! 🎉
            </div>
        </div>
    </div>

    <script>
        let uploadedImage = null;
        let puzzleData = null;
        let canvas, ctx;
        let selectedPiece = null;
        let moveCount = 0;
        let startTime = null;
        let timerInterval = null;
        let showingHint = false;

        // Upload area
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');
        const imagePreview = document.getElementById('imagePreview');
        const previewContainer = document.getElementById('previewContainer');
        const startBtn = document.getElementById('startBtn');

        uploadArea.addEventListener('click', () => fileInput.click());

        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const file = e.dataTransfer.files[0];
            if (file && file.type.startsWith('image/')) {
                handleImageUpload(file);
            }
        });

        fileInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file) {
                handleImageUpload(file);
            }
        });

        function handleImageUpload(file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                uploadedImage = e.target.result;
                imagePreview.src = uploadedImage;
                previewContainer.style.display = 'block';
                startBtn.disabled = false;
            };
            reader.readAsDataURL(file);
        }

        startBtn.addEventListener('click', async () => {
            if (!uploadedImage) return;

            const pieceCount = document.getElementById('pieceCount').value;
            const bgColor = document.getElementById('bgColor').value;

            // Puzzle oluştur
            const response = await fetch('/create_puzzle', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    image: uploadedImage,
                    piece_count: parseInt(pieceCount),
                    bg_color: bgColor
                })
            });

            puzzleData = await response.json();
            startGame();
        });

        function startGame() {
            document.getElementById('setupPanel').style.display = 'none';
            document.getElementById('gameArea').style.display = 'block';
            
            canvas = document.getElementById('puzzleCanvas');
            ctx = canvas.getContext('2d');
            
            canvas.width = puzzleData.canvas_width;
            canvas.height = puzzleData.canvas_height;
            canvas.style.backgroundColor = puzzleData.bg_color;

            moveCount = 0;
            updateMoveCount();
            startTimer();
            drawPuzzle();

            canvas.addEventListener('click', handleCanvasClick);
            document.getElementById('hintBtn').addEventListener('click', showHint);
            document.getElementById('resetBtn').addEventListener('click', resetGame);
        }

        function drawPuzzle() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            puzzleData.pieces.forEach((piece, index) => {
                const img = new Image();
                img.onload = () => {
                    if (piece.correct) {
                        ctx.globalAlpha = 0.7;
                    } else {
                        ctx.globalAlpha = 1.0;
                    }
                    
                    ctx.drawImage(img, piece.x, piece.y, piece.width, piece.height);
                    
                    // Seçili parça vurgusu
                    if (selectedPiece === index) {
                        ctx.strokeStyle = '#FFD700';
                        ctx.lineWidth = 4;
                        ctx.strokeRect(piece.x, piece.y, piece.width, piece.height);
                    } else if (!piece.correct) {
                        ctx.strokeStyle = '#ffffff';
                        ctx.lineWidth = 2;
                        ctx.strokeRect(piece.x, piece.y, piece.width, piece.height);
                    }
                    
                    ctx.globalAlpha = 1.0;
                };
                img.src = 'data:image/png;base64,' + piece.image;
            });

            updateProgress();
        }

        function handleCanvasClick(e) {
            const rect = canvas.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;

            // Tıklanan parçayı bul
            for (let i = puzzleData.pieces.length - 1; i >= 0; i--) {
                const piece = puzzleData.pieces[i];
                if (x >= piece.x && x <= piece.x + piece.width &&
                    y >= piece.y && y <= piece.y + piece.height) {
                    
                    if (selectedPiece === null) {
                        selectedPiece = i;
                    } else if (selectedPiece === i) {
                        selectedPiece = null;
                    } else {
                        swapPieces(selectedPiece, i);
                        selectedPiece = null;
                        moveCount++;
                        updateMoveCount();
                    }
                    drawPuzzle();
                    break;
                }
            }
        }

        function swapPieces(index1, index2) {
            const piece1 = puzzleData.pieces[index1];
            const piece2 = puzzleData.pieces[index2];

            // Pozisyonları değiştir
            const tempX = piece1.x;
            const tempY = piece1.y;
            piece1.x = piece2.x;
            piece1.y = piece2.y;
            piece2.x = tempX;
            piece2.y = tempY;

            // Doğru pozisyonda mı kontrol et
            piece1.correct = (piece1.x === piece1.correct_x && piece1.y === piece1.correct_y);
            piece2.correct = (piece2.x === piece2.correct_x && piece2.y === piece2.correct_y);

            checkWin();
        }

        function checkWin() {
            const allCorrect = puzzleData.pieces.every(piece => piece.correct);
            if (allCorrect) {
                stopTimer();
                document.getElementById('successMessage').style.display = 'block';
                canvas.removeEventListener('click', handleCanvasClick);
            }
        }

        function showHint() {
            if (showingHint) return;
            
            showingHint = true;
            const originalAlpha = ctx.globalAlpha;
            
            // Orijinal resmi göster
            const img = new Image();
            img.onload = () => {
                ctx.globalAlpha = 0.5;
                ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
                ctx.globalAlpha = originalAlpha;
                
                setTimeout(() => {
                    showingHint = false;
                    drawPuzzle();
                }, 2000);
            };
            img.src = uploadedImage;
        }

        function updateMoveCount() {
            document.getElementById('moveCount').textContent = moveCount;
        }

        function updateProgress() {
            const correctPieces = puzzleData.pieces.filter(p => p.correct).length;
            const percentage = Math.round((correctPieces / puzzleData.pieces.length) * 100);
            document.getElementById('progress').textContent = percentage + '%';
        }

        function startTimer() {
            startTime = Date.now();
            timerInterval = setInterval(() => {
                const elapsed = Math.floor((Date.now() - startTime) / 1000);
                const minutes = Math.floor(elapsed / 60).toString().padStart(2, '0');
                const seconds = (elapsed % 60).toString().padStart(2, '0');
                document.getElementById('timer').textContent = `${minutes}:${seconds}`;
            }, 1000);
        }

        function stopTimer() {
            if (timerInterval) {
                clearInterval(timerInterval);
                timerInterval = null;
            }
        }

        function resetGame() {
            location.reload();
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/create_puzzle', methods=['POST'])
def create_puzzle():
    data = request.json
    image_data = data['image'].split(',')[1]
    piece_count = data['piece_count']
    bg_color = data['bg_color']
    
    # Resmi aç
    image_bytes = base64.b64decode(image_data)
    image = Image.open(io.BytesIO(image_bytes))
    
    # RGB'ye çevir
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Resmi yeniden boyutlandır (max 800x600)
    max_width, max_height = 800, 600
    image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
    
    # Grid hesapla
    if piece_count == 20:
        rows, cols = 4, 5
    elif piece_count == 30:
        rows, cols = 5, 6
    elif piece_count == 50:
        rows, cols = 5, 10
    elif piece_count == 100:
        rows, cols = 10, 10
    else:  # 200
        rows, cols = 10, 20
    
    piece_width = image.width // cols
    piece_height = image.height // rows
    
    # Parçaları oluştur
    pieces = []
    for i in range(rows):
        for j in range(cols):
            left = j * piece_width
            top = i * piece_height
            right = left + piece_width
            bottom = top + piece_height
            
            piece_img = image.crop((left, top, right, bottom))
            
            # Parçayı base64'e çevir
            buffer = io.BytesIO()
            piece_img.save(buffer, format='PNG')
            piece_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            pieces.append({
                'image': piece_base64,
                'correct_x': left,
                'correct_y': top,
                'width': piece_width,
                'height': piece_height
            })
    
    # Parçaları karıştır
    random.shuffle(pieces)
    
    # Karıştırılmış pozisyonları ata
    for idx, piece in enumerate(pieces):
        row = idx // cols
        col = idx % cols
        piece['x'] = col * piece_width
        piece['y'] = row * piece_height
        piece['correct'] = (piece['x'] == piece['correct_x'] and 
                          piece['y'] == piece['correct_y'])
    
    return jsonify({
        'pieces': pieces,
        'canvas_width': image.width,
        'canvas_height': image.height,
        'bg_color': bg_color
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)