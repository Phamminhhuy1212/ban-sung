html_code = """<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Survival Shooter 2D</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            user-select: none;
        }

        body {
            background-color: #0f172a;
            color: #f8fafc;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
            overflow: hidden;
        }

        .header {
            text-align: center;
            margin-bottom: 15px;
        }

        .header h1 {
            font-size: 28px;
            color: #38bdf8;
            text-transform: uppercase;
            letter-spacing: 2px;
            text-shadow: 0 0 10px rgba(56, 189, 248, 0.5);
        }

        .instructions {
            font-size: 14px;
            color: #94a3b8;
            margin-top: 5px;
        }

        #gameContainer {
            position: relative;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5), 0 8px 10px -6px rgba(0, 0, 0, 0.5);
            border: 2px solid #334155;
        }

        canvas {
            background-color: #020617;
            display: block;
            cursor: crosshair;
        }

        #uiOverlay {
            position: absolute;
            top: 0;
            left: 0;
            width: 800px;
            height: 600px;
            background: rgba(15, 23, 42, 0.85);
            backdrop-filter: blur(4px);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            opacity: 1;
            transition: opacity 0.3s ease;
            pointer-events: auto;
        }

        #uiOverlay.hidden {
            opacity: 0;
            pointer-events: none;
        }

        .game-title {
            font-size: 42px;
            font-weight: 800;
            color: #ef4444;
            margin-bottom: 10px;
            text-shadow: 0 0 20px rgba(239, 68, 68, 0.6);
        }

        .score-display {
            font-size: 22px;
            color: #f1f5f9;
            margin-bottom: 30px;
        }

        .score-display span {
            color: #f59e0b;
            font-weight: bold;
        }

        .btn-restart {
            padding: 14px 32px;
            font-size: 18px;
            font-weight: 700;
            background: linear-gradient(135deg, #22c55e, #16a34a);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            box-shadow: 0 4px 14px rgba(34, 197, 94, 0.4);
            transition: all 0.2s ease;
        }

        .btn-restart:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(34, 197, 94, 0.6);
            background: linear-gradient(135deg, #4ade80, #22c55e);
        }

        .btn-restart:active {
            transform: translateY(0);
        }
    </style>
</head>
<body>

    <div class="header">
        <h1>🎮 Bắn Súng Sinh Tồn 2D</h1>
        <div class="instructions">Di chuyển: <b>WASD / Phím mũi tên</b> | Bắn: <b>Click chuột trái</b></div>
    </div>

    <div id="gameContainer">
        <canvas id="gameCanvas" width="800" height="600"></canvas>

        <div id="uiOverlay">
            <div id="gameOverTitle" class="game-title">GAME OVER</div>
            <div id="finalScore" class="score-display">Tổng điểm: <span>0</span></div>
            <button id="restartBtn" class="btn-restart">🔄 CHƠI LẠI</button>
        </div>
    </div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const uiOverlay = document.getElementById('uiOverlay');
        const finalScoreText = document.getElementById('finalScore');
        const restartBtn = document.getElementById('restartBtn');

        let animationId;
        let score = 0;
        let isGameOver = false;
        let lastShotTime = 0;
        const cooldownTime = 150; // ms giữa các lần bắn
        let enemySpawnInterval = 1200; // ms xuất hiện kẻ địch
        let baseEnemySpeed = 1.8;
        let lastSpawnTime = 0;
        let lastDifficultyTime = 0;

        const keys = {};

        class Player {
            constructor() {
                this.width = 36;
                this.height = 36;
                this.x = canvas.width / 2 - this.width / 2;
                this.y = canvas.height / 2 - this.height / 2;
                this.speed = 4.5;
                this.maxHealth = 100;
                this.health = this.maxHealth;
            }

            draw() {
                // Người chơi (Hình vuông màu xanh)
                ctx.fillStyle = '#38bdf8';
                ctx.shadowColor = '#38bdf8';
                ctx.shadowBlur = 10;
                ctx.fillRect(this.x, this.y, this.width, this.height);
                ctx.shadowBlur = 0;

                // Thanh máu trên đầu
                const barWidth = 46;
                const barHeight = 6;
                const barX = this.x + this.width / 2 - barWidth / 2;
                const barY = this.y - 12;

                ctx.fillStyle = 'rgba(15, 23, 42, 0.8)';
                ctx.fillRect(barX - 1, barY - 1, barWidth + 2, barHeight + 2);

                ctx.fillStyle = '#ef4444';
                ctx.fillRect(barX, barY, barWidth, barHeight);

                ctx.fillStyle = '#22c55e';
                const currentHealthWidth = Math.max(0, (this.health / this.maxHealth) * barWidth);
                ctx.fillRect(barX, barY, currentHealthWidth, barHeight);
            }

            update() {
                if (keys['KeyA'] || keys['ArrowLeft']) this.x -= this.speed;
                if (keys['KeyD'] || keys['ArrowRight']) this.x += this.speed;
                if (keys['KeyW'] || keys['ArrowUp']) this.y -= this.speed;
                if (keys['KeyS'] || keys['ArrowDown']) this.y += this.speed;

                this.x = Math.max(0, Math.min(canvas.width - this.width, this.x));
                this.y = Math.max(0, Math.min(canvas.height - this.height, this.y));
            }
        }

        class Bullet {
            constructor(startX, startY, targetX, targetY) {
                this.x = startX;
                this.y = startY;
                this.radius = 4;
                this.speed = 11;

                const angle = Math.atan2(targetY - startY, targetX - startX);
                this.vx = Math.cos(angle) * this.speed;
                this.vy = Math.sin(angle) * this.speed;
            }

            draw() {
                ctx.beginPath();
                ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
                ctx.fillStyle = '#f59e0b';
                ctx.shadowColor = '#f59e0b';
                ctx.shadowBlur = 8;
                ctx.fill();
                ctx.shadowBlur = 0;
                ctx.closePath();
            }

            update() {
                this.x += this.vx;
                this.y += this.vy;
            }
        }

        class Enemy {
            constructor(speed) {
                this.width = 28;
                this.height = 28;
                this.speed = speed;

                const side = Math.floor(Math.random() * 4);
                if (side === 0) {
                    this.x = Math.random() * canvas.width;
                    this.y = -this.height;
                } else if (side === 1) {
                    this.x = canvas.width;
                    this.y = Math.random() * canvas.height;
                } else if (side === 2) {
                    this.x = Math.random() * canvas.width;
                    this.y = canvas.height;
                } else {
                    this.x = -this.width;
                    this.y = Math.random() * canvas.height;
                }
            }

            draw() {
                ctx.fillStyle = '#ef4444';
                ctx.shadowColor = '#ef4444';
                ctx.shadowBlur = 6;
                ctx.fillRect(this.x, this.y, this.width, this.height);
                ctx.shadowBlur = 0;
            }

            update(player) {
                const pCenterX = player.x + player.width / 2;
                const pCenterY = player.y + player.height / 2;
                const eCenterX = this.x + this.width / 2;
                const eCenterY = this.y + this.height / 2;

                const dx = pCenterX - eCenterX;
                const dy = pCenterY - eCenterY;
                const dist = Math.hypot(dx, dy);

                if (dist > 0) {
                    this.x += (dx / dist) * this.speed;
                    this.y += (dy / dist) * this.speed;
                }
            }
        }

        let player;
        let bullets = [];
        let enemies = [];

        function initGame() {
            player = new Player();
            bullets = [];
            enemies = [];
            score = 0;
            isGameOver = false;
            baseEnemySpeed = 1.8;
            enemySpawnInterval = 1200;
            lastSpawnTime = performance.now();
            lastDifficultyTime = performance.now();
            uiOverlay.classList.add('hidden');
        }

        window.addEventListener('keydown', (e) => keys[e.code] = true);
        window.addEventListener('keyup', (e) => keys[e.code] = false);

        canvas.addEventListener('mousedown', (e) => {
            if (isGameOver) return;
            const now = performance.now();
            if (now - lastShotTime > cooldownTime) {
                const rect = canvas.getBoundingClientRect();
                const mouseX = e.clientX - rect.left;
                const mouseY = e.clientY - rect.top;

                const pCenterX = player.x + player.width / 2;
                const pCenterY = player.y + player.height / 2;

                bullets.push(new Bullet(pCenterX, pCenterY, mouseX, mouseY));
                lastShotTime = now;
            }
        });

        restartBtn.addEventListener('click', () => {
            initGame();
            animate(performance.now());
        });

        function isColliding(rect1, rect2) {
            return (
                rect1.x < rect2.x + rect2.width &&
                rect1.x + rect1.width > rect2.x &&
                rect1.y < rect2.y + rect2.height &&
                rect1.y + rect1.height > rect2.y
            );
        }

        function animate(timestamp) {
            if (isGameOver) return;

            ctx.clearRect(0, 0, canvas.width, canvas.height);

            // 1. Tăng độ khó theo thời gian (mỗi 8s)
            if (timestamp - lastDifficultyTime > 8000) {
                baseEnemySpeed += 0.25;
                if (enemySpawnInterval > 300) enemySpawnInterval -= 100;
                lastDifficultyTime = timestamp;
            }

            // 2. Tạo kẻ địch
            if (timestamp - lastSpawnTime > enemySpawnInterval) {
                enemies.push(new Enemy(baseEnemySpeed + Math.random() * 0.4));
                lastSpawnTime = timestamp;
            }

            // 3. Người chơi
            player.update();
            player.draw();

            // 4. Bắn đạn
            for (let i = bullets.length - 1; i >= 0; i--) {
                const b = bullets[i];
                b.update();
                b.draw();

                if (b.x < 0 || b.x > canvas.width || b.y < 0 || b.y > canvas.height) {
                    bullets.splice(i, 1);
                }
            }

            // 5. Kẻ địch & Va chạm
            for (let i = enemies.length - 1; i >= 0; i--) {
                const e = enemies[i];
                e.update(player);
                e.draw();

                // Chạm người chơi
                if (isColliding(player, e)) {
                    player.health -= 20;
                    enemies.splice(i, 1);
                    if (player.health <= 0) {
                        player.health = 0;
                        isGameOver = true;
                        endGame();
                    }
                    continue;
                }

                // Chạm đạn
                for (let j = bullets.length - 1; j >= 0; j--) {
                    const b = bullets[j];
                    const bulletRect = { x: b.x - b.radius, y: b.y - b.radius, width: b.radius * 2, height: b.radius * 2 };

                    if (isColliding(e, bulletRect)) {
                        score += 10;
                        enemies.splice(i, 1);
                        bullets.splice(j, 1);
                        break;
                    }
                }
            }

            // 6. Điểm số
            ctx.fillStyle = '#f8fafc';
            ctx.font = '600 20px "Segoe UI", Arial';
            ctx.fillText(`Điểm: ${score}`, 20, 35);

            if (!isGameOver) {
                animationId = requestAnimationFrame(animate);
            }
        }

        function endGame() {
            cancelAnimationFrame(animationId);
            finalScoreText.innerHTML = `Tổng điểm: <span>${score}</span>`;
            uiOverlay.classList.remove('hidden');
        }

        initGame();
        requestAnimationFrame(animate);
    </script>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html_code)

print("File index.html generated successfully.")