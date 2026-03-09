const express = require('express');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

// 静态文件
app.use(express.static('public'));
app.use(express.json());

// 获取最新报告
app.get('/api/latest-report', (req, res) => {
    try {
        const reportsDir = path.join(__dirname, 'reports');

        // 检查报告目录是否存在
        if (!fs.existsSync(reportsDir)) {
            return res.json({
                date: new Date().toISOString().split('T')[0],
                updateTime: new Date().toLocaleString('zh-CN'),
                aStocks: [],
                hkStocks: [],
                news: []
            });
        }

        // 获取所有报告文件
        const files = fs.readdirSync(reportsDir)
            .filter(f => f.endsWith('.json'))
            .sort()
            .reverse();

        if (files.length === 0) {
            return res.json({
                date: new Date().toISOString().split('T')[0],
                updateTime: new Date().toLocaleString('zh-CN'),
                aStocks: [],
                hkStocks: [],
                news: []
            });
        }

        // 读取最新报告
        const latestReportPath = path.join(reportsDir, files[0]);
        const reportData = JSON.parse(fs.readFileSync(latestReportPath, 'utf-8'));

        res.json(reportData);

    } catch (error) {
        console.error('获取报告失败:', error);
        res.status(500).json({
            error: '获取报告失败',
            date: new Date().toISOString().split('T')[0],
            updateTime: new Date().toLocaleString('zh-CN'),
            aStocks: [],
            hkStocks: [],
            news: []
        });
    }
});

// Vercel 需要导出 app
module.exports = app;

// 本地运行
if (require.main === module) {
    app.listen(PORT, () => {
        console.log(`服务器运行在 http://localhost:${PORT}`);
    });
}
