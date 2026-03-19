const express = require('express');
const sqlite3 = require('sqlite3').verbose();
const path = require('path');
const cors = require('cors');
const bcrypt = require('bcryptjs');

const app = express();
const PORT = 3000;

// 中间件
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// 初始化数据库
const db = new sqlite3.Database(path.join(__dirname, 'users.db'), (err) => {
    if (err) {
        console.error('数据库连接失败:', err);
    } else {
        console.log('✅ 数据库连接成功');
        initDatabase();
    }
});

// 创建用户表
function initDatabase() {
    db.run(`
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    `, (err) => {
        if (err) {
            console.error('创建表失败:', err);
        } else {
            console.log('✅ 用户表创建成功');
            // 插入测试用户
            insertTestUsers();
        }
    });
}

// 插入测试用户
async function insertTestUsers() {
    const testUsers = [
        { username: 'shinchan', email: 'shinchan@test.com', password: '123456' },
        { username: 'xiaoxin', email: 'xiaoxin@test.com', password: 'xiaoxin666' },
        { username: 'admin', email: 'admin@test.com', password: 'admin888' }
    ];

    for (const user of testUsers) {
        const hashedPassword = await bcrypt.hash(user.password, 10);
        db.run(
            `INSERT OR IGNORE INTO users (username, email, password) VALUES (?, ?, ?)`,
            [user.username, user.email, hashedPassword],
            (err) => {
                if (err && !err.message.includes('UNIQUE constraint failed')) {
                    console.error('插入测试用户失败:', err);
                }
            }
        );
    }
    console.log('✅ 测试用户已创建');
    console.log('   用户名: shinchan, 密码: 123456');
    console.log('   用户名: xiaoxin, 密码: xiaoxin666');
    console.log('   用户名: admin, 密码: admin888');
}

// 注册接口
app.post('/api/register', async (req, res) => {
    const { username, email, password } = req.body;

    if (!username || !email || !password) {
        return res.status(400).json({ success: false, message: '请填写所有字段' });
    }

    if (password.length < 6) {
        return res.status(400).json({ success: false, message: '密码至少6位' });
    }

    try {
        const hashedPassword = await bcrypt.hash(password, 10);
        
        db.run(
            `INSERT INTO users (username, email, password) VALUES (?, ?, ?)`,
            [username, email, hashedPassword],
            function(err) {
                if (err) {
                    if (err.message.includes('UNIQUE constraint failed')) {
                        return res.status(400).json({ success: false, message: '用户名或邮箱已存在' });
                    }
                    return res.status(500).json({ success: false, message: '注册失败' });
                }
                res.json({ success: true, message: '注册成功', userId: this.lastID });
            }
        );
    } catch (error) {
        res.status(500).json({ success: false, message: '服务器错误' });
    }
});

// 登录接口
app.post('/api/login', async (req, res) => {
    const { username, password } = req.body;

    if (!username || !password) {
        return res.status(400).json({ success: false, message: '请填写用户名和密码' });
    }

    db.get(
        `SELECT * FROM users WHERE username = ? OR email = ?`,
        [username, username],
        async (err, user) => {
            if (err) {
                return res.status(500).json({ success: false, message: '服务器错误' });
            }

            if (!user) {
                return res.status(401).json({ success: false, message: '用户名或密码错误' });
            }

            const isValidPassword = await bcrypt.compare(password, user.password);
            
            if (!isValidPassword) {
                return res.status(401).json({ success: false, message: '用户名或密码错误' });
            }

            res.json({
                success: true,
                message: '登录成功',
                user: {
                    id: user.id,
                    username: user.username,
                    email: user.email
                }
            });
        }
    );
});

// 获取所有用户（仅用于测试）
app.get('/api/users', (req, res) => {
    db.all(`SELECT id, username, email, created_at FROM users`, [], (err, rows) => {
        if (err) {
            return res.status(500).json({ success: false, message: '查询失败' });
        }
        res.json({ success: true, users: rows });
    });
});

// 启动服务器
app.listen(PORT, () => {
    console.log(`\n🚀 服务器运行在 http://localhost:${PORT}`);
    console.log(`📁 项目目录: ${__dirname}`);
    console.log(`\n📝 可用接口:`);
    console.log(`   POST http://localhost:${PORT}/api/login    - 登录`);
    console.log(`   POST http://localhost:${PORT}/api/register - 注册`);
    console.log(`   GET  http://localhost:${PORT}/api/users    - 查看所有用户`);
    console.log(`\n🌐 访问 http://localhost:${PORT} 查看登录页面`);
});

module.exports = app;
