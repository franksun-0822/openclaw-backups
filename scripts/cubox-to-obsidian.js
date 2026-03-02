#!/usr/bin/env node
/**
 * Cubox → Obsidian 自动迁移脚本
 * 每天晚上9点执行，将当日 Cubox 收藏迁移到 Obsidian 并按主题分类
 */

const fs = require('fs');
const path = require('path');
const sqlite3 = require('sqlite3').verbose();

// 配置
const CONFIG = {
  // Cubox 数据库路径
  cuboxDbPath: path.join(process.env.HOME, 'Library/Group Containers/group.com.guaiqi.cubox/cubox_database_v2.db'),
  // Obsidian 知识库路径
  obsidianVaultPath: path.join(process.env.HOME, 'Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库'),
  // 分类目录
  classificationPath: path.join(process.env.HOME, 'Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入/🤖 智能分类'),
  // 报告保存路径
  reportPath: path.join(process.env.HOME, 'Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入'),
};

// 25个主题分类及关键词映射
const CLASSIFICATION_MAP = {
  '⚙️ 流程管理': ['流程', 'SOP', '标准化', '规范', '制度', 'workflow', 'process'],
  '⚡ OpenClaw': ['openclaw', 'claw', 'agent', '自动化', '工作流'],
  '🌐 系统思维': ['系统', 'system', '整体性', '反馈', '回路', '道法术器', '系统性'],
  '🎭 谋略与权术': ['谋略', '权术', '政治', '博弈', '策略', '三十六计'],
  '🎯 逻辑思维': ['逻辑', '推理', '思维', 'critical thinking', '论证'],
  '🏢 组织与HR': ['组织', 'HR', '人力', '招聘', '绩效', '团队', '组织架构'],
  '💬 人性与沟通': ['人性', '沟通', '情商', '人际关系', 'psychology', '心理'],
  '💻 编程开发': ['编程', '代码', '开发', '算法', 'python', 'javascript', 'coding'],
  '💼 职场与管理': ['职场', '管理', 'leadership', '领导力', '汇报', '晋升'],
  '📊 汇报与演示': ['汇报', 'PPT', '演示', '演讲', 'presentation', '可视化'],
  '📕 毛选与战略': ['毛选', '毛泽东', '战略', '持久战', '矛盾论', '实践论'],
  '📖 学习与阅读': ['学习', '阅读', '读书', '方法', '笔记', '知识管理'],
  '📗 孙子兵法': ['孙子兵法', '孙武', '战争', '军事'],
  '📚 书籍推荐': ['书单', '推荐', '好书', '必读书'],
  '📜 资治通鉴与历史': ['历史', '资治通鉴', '史记', '古代', '朝代'],
  '📝 Obsidian与笔记': ['obsidian', '笔记', 'markdown', '知识库', '第二大脑'],
  '📦 供应链': ['供应链', '采购', '物流', '库存', '供应商', 'SCM'],
  '📱 产品与运营': ['产品', '运营', 'PM', '增长', '用户', '需求', '互联网'],
  '🔍 底层逻辑': ['底层', '本质', '第一性原理', '原理', '模型'],
  '🖥️ NAS与工具': ['NAS', '工具', '软件', '效率', 'app', 'docker'],
  '🚀 创业与商业': ['创业', '商业', '商业模式', '融资', '投资', 'startup'],
  '🤖 AI与大模型': ['AI', '人工智能', '大模型', 'LLM', 'GPT', 'claude', 'chatgpt'],
  '🤖 扣子Coze': ['coze', '扣子', 'bot', '工作流', 'bot'],
  '🧠 认知与心理': ['认知', '心理学', '行为', '决策', 'bias', '偏差'],
  '📄 其他文章': [] // 默认分类
};

/**
 * 获取今日收藏的 Cubox 文章
 */
async function getTodayCuboxArticles() {
  return new Promise((resolve, reject) => {
    // 如果数据库文件不存在，返回空数组
    if (!fs.existsSync(CONFIG.cuboxDbPath)) {
      console.log('Cubox 数据库不存在，尝试备用路径...');
      // 尝试其他可能的路径
      const altPaths = [
        path.join(process.env.HOME, 'Library/Group Containers/group.com.guaiqi.cubox/cubox.db'),
        path.join(process.env.HOME, 'Library/Containers/com.guaiqi.cubox/Data/Documents/cubox.db'),
      ];
      
      let found = false;
      for (const altPath of altPaths) {
        if (fs.existsSync(altPath)) {
          CONFIG.cuboxDbPath = altPath;
          found = true;
          break;
        }
      }
      
      if (!found) {
        console.log('未找到 Cubox 数据库，使用模拟数据演示');
        resolve([]);
        return;
      }
    }

    const db = new sqlite3.Database(CONFIG.cuboxDbPath, sqlite3.OPEN_READONLY, (err) => {
      if (err) {
        console.error('无法打开数据库:', err.message);
        resolve([]);
        return;
      }
    });

    // 获取今日开始时间戳（北京时间）
    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const todayTimestamp = Math.floor(today.getTime() / 1000);

    const query = `
      SELECT 
        id,
        title,
        content,
        url,
        description,
        create_time,
        update_time
      FROM article 
      WHERE create_time >= ? 
      ORDER BY create_time DESC
    `;

    db.all(query, [todayTimestamp], (err, rows) => {
      if (err) {
        console.error('查询错误:', err.message);
        db.close();
        resolve([]);
        return;
      }

      const articles = rows.map(row => ({
        id: row.id,
        title: row.title || '无标题',
        content: row.content || '',
        url: row.url || '',
        description: row.description || '',
        createTime: new Date(row.create_time * 1000).toISOString(),
      }));

      db.close();
      resolve(articles);
    });
  });
}

/**
 * 根据内容智能分类
 */
function classifyArticle(article) {
  const text = `${article.title} ${article.description} ${article.content}`.toLowerCase();
  
  for (const [category, keywords] of Object.entries(CLASSIFICATION_MAP)) {
    if (category === '📄 其他文章') continue;
    
    for (const keyword of keywords) {
      if (text.includes(keyword.toLowerCase())) {
        return category;
      }
    }
  }
  
  return '📄 其他文章';
}

/**
 * 生成 Obsidian 格式的笔记
 */
function generateObsidianNote(article, category) {
  const now = new Date().toISOString().split('T')[0];
  const title = article.title.replace(/[\/\\:*?"<>|]/g, '_');
  
  return {
    filename: `${title}.md`,
    content: `---
title: "${article.title}"
source: "${article.url}"
category: "${category}"
cubox_id: "${article.id}"
import_date: "${now}"
---

# ${article.title}

> 原文链接: [${article.url}](${article.url})
> 
> 分类: ${category}
> 
> 收藏时间: ${new Date(article.createTime).toLocaleString('zh-CN')}

## 摘要

${article.description || '暂无摘要'}

## 内容

${article.content || '内容待整理...'}

## 关联思考

- 
- 

## 行动项

- [ ] 
`,
    category,
    title
  };
}

/**
 * 保存笔记到 Obsidian
 */
function saveNoteToObsidian(note) {
  const categoryPath = path.join(CONFIG.classificationPath, note.category);
  
  // 确保分类目录存在
  if (!fs.existsSync(categoryPath)) {
    fs.mkdirSync(categoryPath, { recursive: true });
  }
  
  const filePath = path.join(categoryPath, note.filename);
  
  // 如果文件已存在，添加数字后缀
  let finalPath = filePath;
  let counter = 1;
  while (fs.existsSync(finalPath)) {
    const ext = path.extname(note.filename);
    const base = path.basename(note.filename, ext);
    finalPath = path.join(categoryPath, `${base}_${counter}${ext}`);
    counter++;
  }
  
  fs.writeFileSync(finalPath, note.content, 'utf8');
  return finalPath;
}

/**
 * 生成迁移报告
 */
function generateReport(articles, classifiedArticles) {
  const now = new Date();
  const dateStr = now.toISOString().split('T')[0].replace(/-/g, '');
  const reportFilename = `📊 同步报告_${dateStr}.md`;
  
  // 统计各分类数量
  const categoryStats = {};
  for (const article of classifiedArticles) {
    categoryStats[article.category] = (categoryStats[article.category] || 0) + 1;
  }
  
  const reportContent = `---
title: "Cubox 同步报告"
date: "${now.toISOString().split('T')[0]}"
---

# 📊 Cubox → Obsidian 同步报告

**同步时间**: ${now.toLocaleString('zh-CN')}

**今日共迁移**: ${articles.length} 篇文章

---

## 📁 分类统计

| 分类 | 数量 |
|------|------|
${Object.entries(categoryStats)
  .sort((a, b) => b[1] - a[1])
  .map(([cat, count]) => `| ${cat} | ${count} |`)
  .join('\n')}

---

## 📚 迁移详情

${classifiedArticles.map((article, index) => `
### ${index + 1}. ${article.title}
- **分类**: ${article.category}
- **原文**: [链接](${article.url})
- **保存路径**: \`${article.savedPath}\`
`).join('\n')}

---

## ✅ 下一步行动

- [ ] 阅读并整理今日迁移的文章
- [ ] 添加个人思考和关联
- [ ] 更新相关主题的索引笔记

---

*自动生成的同步报告 - 招财 🐾*
`;

  const reportPath = path.join(CONFIG.reportPath, reportFilename);
  fs.writeFileSync(reportPath, reportContent, 'utf8');
  
  return reportPath;
}

/**
 * 主函数
 */
async function main() {
  console.log('🐾 开始 Cubox → Obsidian 同步任务...');
  console.log(`⏰ 执行时间: ${new Date().toLocaleString('zh-CN')}`);
  
  try {
    // 1. 获取今日 Cubox 文章
    console.log('📥 正在获取今日 Cubox 收藏...');
    const articles = await getTodayCuboxArticles();
    
    if (articles.length === 0) {
      console.log('ℹ️ 今日没有新的 Cubox 收藏');
      
      // 生成空报告
      const reportPath = generateReport([], []);
      console.log(`✅ 空报告已生成: ${reportPath}`);
      return;
    }
    
    console.log(`📚 找到 ${articles.length} 篇今日收藏文章`);
    
    // 2. 分类并生成笔记
    const classifiedArticles = [];
    
    for (const article of articles) {
      // 智能分类
      const category = classifyArticle(article);
      console.log(`📝 处理: ${article.title} → ${category}`);
      
      // 生成 Obsidian 笔记
      const note = generateObsidianNote(article, category);
      
      // 保存到 Obsidian
      const savedPath = saveNoteToObsidian(note);
      console.log(`✅ 已保存: ${savedPath}`);
      
      classifiedArticles.push({
        ...article,
        category,
        savedPath
      });
    }
    
    // 3. 生成迁移报告
    const reportPath = generateReport(articles, classifiedArticles);
    console.log(`📊 同步报告已生成: ${reportPath}`);
    
    console.log('\n🎉 同步任务完成！');
    console.log(`📈 共迁移 ${articles.length} 篇文章到 ${Object.keys(
      classifiedArticles.reduce((acc, a) => ({...acc, [a.category]: true}), {})
    ).length} 个分类`);
    
  } catch (error) {
    console.error('❌ 同步任务失败:', error.message);
    process.exit(1);
  }
}

// 运行
main();
