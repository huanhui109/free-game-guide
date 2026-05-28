// Game Website - Interactive Script v2.0
// Powered by JARVIS · front-end-design skill
// Last Updated: 2026-03-18

// Configuration
const CONFIG = {
  apiEndpoint: '/api/games',
  updateWebhook: '/api/update',
  autoUpdateInterval: 3600000, // 1 hour
  version: '2.0.0',
  feishuDoc: 'https://www.feishu.cn/docx/R7AjdZExyo8P10xaDlAcYF6dnsf'
};

// State
let currentFilter = 'all';
let gamesData = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
  console.log('🎮 Game Website v' + CONFIG.version + ' Loaded');
  console.log('📡 API Endpoint:', CONFIG.apiEndpoint);
  console.log('📄 Feishu Doc:', CONFIG.feishuDoc);
  
  loadGameData();
  setupFilters();
  setupNavigation();
  setupScrollSpy();
});

// Load Game Data
async function loadGameData() {
  try {
    const response = await fetch('data.json?t=' + Date.now());
    gamesData = await response.json();
    
    // Update stats with animation
    animateStat('steam-count', gamesData.steam.count);
    animateStat('epic-count', gamesData.epic.count);
    animateStat('featured-count', gamesData.featured.length);
    animateStat('total-count', gamesData.steam.count + gamesData.epic.count);
    
    // Render sections
    renderFeatured();
    renderGames('steam-grid', gamesData.steam.games, 20);
    renderGames('epic-grid', gamesData.epic.games, 15);
    renderGames('top-rated-grid', gamesData.topRated.games, 20);
    
    // Update footer
    updateFooter(gamesData.meta);
    
    // Render news
    renderNews(gamesData.news || []);
    
    // Hide loading
    document.getElementById('loading').style.display = 'none';
    
    console.log('✅ Game data loaded successfully');
  } catch (error) {
    console.error('❌ Failed to load game data:', error);
    showErrorMessage();
  }
}

// Animate Stat Numbers
function animateStat(elementId, target) {
  const element = document.getElementById(elementId);
  if (!element) return;
  
  const duration = 1500;
  const start = 0;
  const increment = target / (duration / 16);
  let current = start;
  
  const timer = setInterval(() => {
    current += increment;
    if (current >= target) {
      element.textContent = target;
      clearInterval(timer);
    } else {
      element.textContent = Math.floor(current);
    }
  }, 16);
}

// Render Featured Games
function renderFeatured() {
  const container = document.getElementById('featured-grid');
  if (!container || !gamesData?.featured) return;
  
  container.innerHTML = '';
  
  gamesData.featured.forEach(game => {
    const card = createFeaturedCard(game);
    container.appendChild(card);
  });
}

// Create Featured Card
function createFeaturedCard(game) {
  const card = document.createElement('div');
  card.className = 'featured-card';
  
  card.innerHTML = `
    <h3 class="featured-title">${game.icon} ${game.name}</h3>
    <div style="display: flex; gap: 0.5rem; margin-bottom: 0.5rem; flex-wrap: wrap;">
      <span class="game-tag tag-type">${game.typeName}</span>
      <span class="game-tag tag-rating">⭐ ${game.rating.toFixed(1)}</span>
    </div>
    <p style="color: var(--text-secondary); font-size: 0.9rem; margin-bottom: 1rem;">
      ${game.description}
    </p>
    <a href="${game.link}" target="_blank" rel="noopener" class="game-link" style="width: 100%; justify-content: center;">
      🎮 免费下载
    </a>
  `;
  
  return card;
}

// Render Games
function renderGames(containerId, games, limit = 12) {
  const container = document.getElementById(containerId);
  if (!container || !games) return;
  
  container.innerHTML = '';
  
  const displayGames = games.slice(0, limit);
  
  displayGames.forEach(game => {
    const card = createGameCard(game);
    container.appendChild(card);
  });
  
  // Show "View More" button if there are more games
  if (games.length > limit) {
    const moreBtn = document.createElement('div');
    moreBtn.style.cssText = 'grid-column: 1/-1; text-align: center; padding: 2rem;';
    moreBtn.innerHTML = `
      <button class="filter-btn" onclick="loadMoreGames('${containerId}')">
        加载更多 (${games.length - limit} 款游戏)
      </button>
    `;
    container.appendChild(moreBtn);
  }
}

// Create Game Card
function createGameCard(game) {
  const card = document.createElement('div');
  card.className = 'game-card';
  card.setAttribute('data-type', game.type);
  
  const platformClass = game.platform?.toLowerCase().includes('steam') ? 'steam' : 'epic';
  
  card.innerHTML = `
    <div class="game-card-content">
      <div class="game-banner ${platformClass}">
        <span class="platform-badge ${platformClass}">${game.platform}</span>
        ${game.icon || '🎮'}
      </div>
      <div class="game-info">
        <h3 class="game-title">${game.name}</h3>
        <div class="game-meta">
          <span class="game-tag tag-type">${game.typeName || game.type}</span>
          <span class="game-tag tag-rating">⭐ ${game.rating?.toFixed(1) || 'N/A'}</span>
        </div>
        <div class="game-rating">
          <span class="stars">${getStars(game.rating || 4.0)}</span>
          ${game.players ? `<span class="rating-value">${game.players}</span>` : ''}
        </div>
        <p class="game-description">${game.description || '暂无描述'}</p>
        <a href="${game.link}" target="_blank" rel="noopener" class="game-link">
          🎮 前往下载
        </a>
      </div>
    </div>
  `;
  
  return card;
}

// Get Star Rating
function getStars(rating) {
  const fullStars = Math.floor(rating);
  const hasHalfStar = rating % 1 >= 0.5;
  let stars = '★'.repeat(fullStars);
  if (hasHalfStar) stars += '½';
  stars += '☆'.repeat(5 - fullStars - (hasHalfStar ? 1 : 0));
  return stars;
}

// Setup Filters
function setupFilters() {
  const filterBtns = document.querySelectorAll('.filter-btn[data-filter]');
  filterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      filterBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      
      currentFilter = btn.getAttribute('data-filter');
      filterGames(currentFilter);
    });
  });
}

// Filter Games
function filterGames(filter) {
  if (!gamesData) return;
  
  const steamGrid = document.getElementById('steam-grid');
  if (!steamGrid) return;
  
  let filteredGames = gamesData.steam.games;
  
  if (filter !== 'all') {
    filteredGames = gamesData.steam.games.filter(game => 
      game.type === filter
    );
  }
  
  renderGames('steam-grid', filteredGames, 20);
}

// Setup Navigation
function setupNavigation() {
  const navLinks = document.querySelectorAll('.nav-btn');
  navLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      navLinks.forEach(l => l.classList.remove('active'));
      link.classList.add('active');
    });
  });
}

// Setup Scroll Spy
function setupScrollSpy() {
  const sections = document.querySelectorAll('section[id]');
  
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const id = entry.target.getAttribute('id');
        document.querySelectorAll('.nav-btn').forEach(btn => {
          btn.classList.remove('active');
          if (btn.getAttribute('href') === `#${id}`) {
            btn.classList.add('active');
          }
        });
      }
    });
  }, { threshold: 0.3 });
  
  sections.forEach(section => observer.observe(section));
}

// Update Footer
function updateFooter(meta) {
  const lastUpdateEl = document.getElementById('last-update');
  const nextUpdateEl = document.getElementById('next-update');
  
  if (lastUpdateEl && meta?.lastUpdated) {
    const date = new Date(meta.lastUpdated);
    lastUpdateEl.textContent = date.toLocaleString('zh-CN');
  }
  
  if (nextUpdateEl && meta?.nextUpdate) {
    const date = new Date(meta.nextUpdate);
    nextUpdateEl.textContent = date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
  }
}

// Show Error Message
function showErrorMessage() {
  const loading = document.getElementById('loading');
  if (loading) {
    loading.innerHTML = `
      <div style="text-align: center; padding: 2rem;">
        <p style="font-size: 3rem; margin-bottom: 1rem;">⚠️</p>
        <p style="color: var(--neon-pink); font-weight: 600;">数据加载失败</p>
        <p style="color: var(--text-secondary); margin-top: 0.5rem;">请检查 data.json 文件是否存在</p>
        <button class="filter-btn" onclick="location.reload()" style="margin-top: 1rem;">
          🔄 重新加载
        </button>
      </div>
    `;
    loading.style.display = 'block';
  }
}

// Load More Games (global function)
window.loadMoreGames = function(containerId) {
  if (!gamesData) return;
  
  let games = [];
  if (containerId === 'steam-grid') games = gamesData.steam.games;
  else if (containerId === 'epic-grid') games = gamesData.epic.games;
  else if (containerId === 'top-rated-grid') games = gamesData.topRated.games;
  
  renderGames(containerId, games, games.length);
};

// Auto Update Check
setInterval(async () => {
  console.log('🔄 Checking for game data updates...');
  try {
    const response = await fetch('data.json?t=' + Date.now());
    const newData = await response.json();
    
    if (newData.meta?.lastUpdated !== gamesData?.meta?.lastUpdated) {
      console.log('✅ New data available, reloading...');
      gamesData = newData;
      loadGameData();
      showUpdateNotification();
    }
  } catch (error) {
    console.log('⚠️ Update check failed');
  }
}, CONFIG.autoUpdateInterval);

// Show Update Notification
function showUpdateNotification() {
  const notification = document.createElement('div');
  notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: var(--neon-cyan);
    color: var(--bg-dark);
    padding: 1rem 2rem;
    border-radius: 12px;
    font-weight: bold;
    z-index: 10000;
    box-shadow: 0 4px 20px rgba(0, 245, 212, 0.4);
    animation: slideIn 0.3s ease;
  `;
  notification.textContent = '🎮 游戏数据已更新!';
  document.body.appendChild(notification);
  
  setTimeout(() => notification.remove(), 3000);
}

// Render News
function renderNews(news) {
  const container = document.getElementById("news-grid");
  if (!container || !news || news.length === 0) {
    if (container) {
      container.innerHTML = `<div class="news-empty">📭 暂无游戏资讯</div>`;
    }
    return;
  }
  
  container.innerHTML = "";
  
  news.forEach(item => {
    const card = createNewsCard(item);
    container.appendChild(card);
  });
}

// Create News Card
function createNewsCard(item) {
  const card = document.createElement("div");
  card.className = "news-card";
  
  const sourceClass = item.source?.toLowerCase() === "steam" ? "steam" : "epic";
  const sourceIcon = item.source?.toLowerCase() === "steam" ? "🔵" : "🟢";
  
  card.innerHTML = `
    <span class="news-source ${sourceClass}">${sourceIcon} ${item.source || "游戏"}</span>
    <h3 class="news-title">${item.title}</h3>
    <p class="news-summary">${item.summary}</p>
    <div class="news-footer">
      <span class="news-date">📅 ${item.date || "-"}</span>
      <a href="${item.url || "#"}" target="_blank" rel="noopener" class="news-link">
        查看详情 →
      </a>
    </div>
  `;
  
  return card;
}

console.log("🎮 Game Website Script v" + CONFIG.version + " Loaded");;
console.log('🔧 front-end-design skill by JARVIS');
