const { chromium } = require('playwright');

const url = process.argv[2] || 'https://mp.weixin.qq.com/s/674syz0nEs6F6f1tAw4rIA';

(async () => {
  console.log('🚀 启动浏览器...');
  
  const browser = await chromium.launch({ 
    headless: true,
    args: [
      '--disable-blink-features=AutomationControlled',
      '--disable-web-security',
      '--disable-features=IsolateOrigins,site-per-process'
    ]
  });
  
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.36 MicroMessenger/8.0.38',
    viewport: { width: 375, height: 812 },
    deviceScaleFactor: 3,
    locale: 'zh-CN',
    timezoneId: 'Asia/Shanghai'
  });
  
  // 注入反检测脚本
  await context.addInitScript(() => {
    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
    Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
    window.chrome = { runtime: {} };
  });
  
  const page = await context.newPage();
  
  console.log('📱 模拟 iPhone 微信环境');
  console.log(`🌐 打开页面: ${url}`);
  
  try {
    await page.goto(url, { 
      waitUntil: 'networkidle',
      timeout: 30000 
    });
    
    console.log('⏳ 等待页面渲染...');
    await page.waitForTimeout(5000);
    
    // 检查是否被拦截
    const checkBlocked = await page.evaluate(() => {
      const bodyText = document.body.innerText;
      return bodyText.includes('请在微信客户端打开') || 
             bodyText.includes('访问被拒绝') ||
             bodyText.includes('验证');
    });
    
    if (checkBlocked) {
      console.log('⚠️ 检测到微信拦截，切换到 jina.ai 备用方案...');
      await page.goto(`https://r.jina.ai/http://mp.weixin.qq.com/s/674syz0nEs6F6f1tAw4rIA`, { 
        waitUntil: 'domcontentloaded' 
      });
      await page.waitForTimeout(3000);
    }
    
    console.log('🔍 提取文章内容...');
    
    const article = await page.evaluate(() => {
      // 微信文章选择器
      const titleSelectors = ['#activity_name', 'h2.rich_media_title', '.rich_media_title', 'h1', 'h2'];
      const contentSelectors = ['#js_content', '.rich_media_content', '#content', 'article', '.rich_media_area_primary'];
      
      let title = '';
      for (const sel of titleSelectors) {
        const el = document.querySelector(sel);
        if (el && el.innerText.trim()) {
          title = el.innerText.trim();
          if (title.length < 200) break; // 过滤掉太长的
        }
      }
      
      let content = '';
      for (const sel of contentSelectors) {
        const el = document.querySelector(sel);
        if (el && el.innerText.trim()) {
          content = el.innerText.trim();
          break;
        }
      }
      
      // 获取所有图片
      const images = [];
      document.querySelectorAll('img').forEach(img => {
        if (img.src && !img.src.includes('data:') && img.width > 100) {
          images.push(img.src);
        }
      });
      
      // 获取作者
      let author = '';
      const authorEl = document.querySelector('#js_name, .profile_nickname, .rich_media_meta_nickname');
      if (authorEl) author = authorEl.innerText.trim();
      
      return { title, content: content.substring(0, 8000), author, images: images.slice(0, 10), url: window.location.href };
    });
    
    console.log('\n' + '='.repeat(50));
    console.log('✅ 抓取成功！');
    console.log('='.repeat(50));
    console.log(`\n📌 标题: ${article.title || '未获取到标题'}`);
    console.log(`✍️ 作者: ${article.author || '未知'}`);
    console.log(`🖼️ 图片数: ${article.images.length}`);
    console.log(`📝 内容长度: ${article.content.length} 字符`);
    console.log(`🔗 实际 URL: ${article.url}`);
    console.log('\n📄 内容预览 (前 1000 字):');
    console.log('-'.repeat(50));
    console.log(article.content.substring(0, 1000) + (article.content.length > 1000 ? '...' : ''));
    console.log('-'.repeat(50));
    
    // 保存完整内容到文件
    const fs = require('fs');
    const outputPath = '/Users/sunhongliang/.openclaw/workspace/wechat_article.txt';
    fs.writeFileSync(outputPath, `
标题: ${article.title}
作者: ${article.author}
链接: ${url}
抓取时间: ${new Date().toISOString()}

==================
内容:
==================
${article.content}

==================
图片链接:
==================
${article.images.join('\n')}
    `.trim());
    
    console.log(`\n💾 完整内容已保存: ${outputPath}`);
    
  } catch (err) {
    console.error('❌ 抓取失败:', err.message);
    await page.screenshot({ path: '/Users/sunhongliang/.openclaw/workspace/wechat_error.png' });
    console.log('📸 错误截图已保存: wechat_error.png');
  }
  
  await browser.close();
  console.log('\n🏁 完成');
})();
