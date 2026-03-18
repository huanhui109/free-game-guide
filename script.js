// Game Website - Interactive Script
// Version: 1.0.0
// Last Updated: 2026-03-18

// Configuration - 数据更新接口配置
const CONFIG = {
  apiEndpoint: 'https://api.example.com/games',  // API 端点
  updateWebhook: '/api/update',                   // Webhook 路径
  autoUpdateInterval: 3600000,                    // 自动更新间隔 (1 小时)
  version: '1.0.0'
};

// State
let currentFilter = 'all';
let gamesData = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
  console.log('🎮 Game Website Loaded - Version:', CONFIG.version);
  loadGameData();
  setupFilters();
  setupNavigation();
  updateLastModified();
});

// Load Game Data
async function loadGameData() {
  try {
    const response = await fetch('data.json');
    gamesData = await response.json();
    
    // Update stats
    document.getElementById('steam-count').textContent = gamesData.steam.count;
    document.getElementById('epic-count').textContent = gamesData.epic.count;
    document.getElementById('high-rating-count').textContent = gamesData.highRating.count;
    document.getElementById('total-count').textContent = 
      gamesData.steam.count + gamesData.epic.count + gamesData.highRating.count;
    
    // Render games
    renderGames('steam-grid', gamesData.steam.games);
    renderGames('epic-grid', gamesData.epic.games);
    renderGames('high-rating-grid', gamesData.highRating.games);
    
    // Update API endpoint display
    document.getElementById('api-endpoint').textContent = CONFIG.apiEndpoint;
    document.getElementById('api-endpoint').href = CONFIG.apiEndpoint;
    
    console.log('✅ Game data loaded successfully');
  } catch (error) {
    console.error('❌ Failed to load game data:', error);
    // Fallback: show loading message
    showFallbackMessage();
  }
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
        加载更多 (${games.length - limit} 款)
      </button>
    `;
    container.appendChild(moreBtn);
  }
}

// Create Game Card
function createGameCard(game) {
  const card = document.createElement('div');
  card.className = 'game-card';
  card.setAttribute('data-type', game.type || game.platform?.toLowerCase());
  
  const platformClass = game.platform ? 
    (game.platform.includes('Steam') ? 'tag-steam' : 'tag-epic') : 
    (game.link?.includes('steam') ? 'tag-steam' : 'tag-epic');
  
  const platformName = game.platform || (game.link?.includes('steam') ? 'Steam' : 'Epic');
  
  card.innerHTML = `
    <div class="game-image">${game.image || game.game?.image || '🎮'}</div>
    <div class="game-info">
      <h3 class="game-title">${game.name || game.game?.name || 'Unknown'}</h3>
      <div class="game-meta">
        <span class="game-tag ${platformClass}">${platformName}</span>
        <span class="game-tag tag-type">${game.typeName || game.type || '游戏'}</span>
      </div>
      <div class="game-rating">
        <span class="stars">${getStars(game.rating || 4.0)}</span>
        <span class="rating-number">${(game.rating || 4.0).toFixed(1)}</span>
        ${game.players ? `<span class="rating-number">| ${game.players}</span>` : ''}
      </div>
      <p class="game-description">${game.description || game.game?.description || '暂无描述'}</p>
    </div>
  `;
  
  // Add click handler
  card.addEventListener('click', () => {
    const link = game.link || game.game?.link;
    if (link) window.open(link, '_blank');
  });
  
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
      // Update active state
      filterBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      
      // Apply filter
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
  
  renderGames('steam-grid', filteredGames, 50);
}

// Setup Navigation
function setupNavigation() {
  const navLinks = document.querySelectorAll('.nav-links a');
  navLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      navLinks.forEach(l => l.classList.remove('active'));
      link.classList.add('active');
    });
  });
}

// Update Last Modified
function updateLastModified() {
  const lastUpdateEl = document.getElementById('last-update');
  if (lastUpdateEl && gamesData?.meta?.lastUpdated) {
    const date = new Date(gamesData.meta.lastUpdated);
    lastUpdateEl.textContent = date.toLocaleDateString('zh-CN');
  }
}

// Show Fallback Message
function showFallbackMessage() {
  const containers = ['steam-grid', 'epic-grid', 'high-rating-grid'];
  containers.forEach(id => {
    const container = document.getElementById(id);
    if (container) {
      container.innerHTML = `
        <div style="grid-column: 1/-1; text-align: center; padding: 3rem; color: var(--text-secondary);">
          <p style="font-size: 1.2rem; margin-bottom: 1rem;">🔄 正在加载游戏数据...</p>
          <p>如果长时间未加载，请检查 data.json 文件是否存在</p>
        </div>
      `;
    }
  });
}

// Load More Games (global function for onclick)
window.loadMoreGames = function(containerId) {
  if (!gamesData) return;
  
  let games = [];
  if (containerId === 'steam-grid') games = gamesData.steam.games;
  else if (containerId === 'epic-grid') games = gamesData.epic.games;
  else if (containerId === 'high-rating-grid') games = gamesData.highRating.games;
  
  renderGames(containerId, games, games.length);
};

// Auto Update Check (预留自动更新接口)
setInterval(async () => {
  console.log('🔄 Checking for game data updates...');
  try {
    const response = await fetch('data.json?t=' + Date.now());
    const newData = await response.json();
    
    if (newData.meta?.lastUpdated !== gamesData?.meta?.lastUpdated) {
      console.log('✅ New data available, reloading...');
      gamesData = newData;
      loadGameData();
      
      // Show update notification
      showUpdateNotification();
    }
  } catch (error) {
    console.log('⚠️ No updates available or check failed');
  }
}, CONFIG.autoUpdateInterval);

// Show Update Notification
function showUpdateNotification() {
  const notification = document.createElement('div');
  notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: var(--neon-green);
    color: var(--bg-primary);
    padding: 1rem 2rem;
    border-radius: 12px;
    font-weight: bold;
    z-index: 1000;
    animation: slideIn 0.3s ease;
  `;
  notification.textContent = '🎮 游戏数据已更新!';
  document.body.appendChild(notification);
  
  setTimeout(() => notification.remove(), 3000);
}

// Webhook Handler (预留 Webhook 接口)
// POST /api/update
// Body: { "action": "update", "source": "webhook" }
if (window.location.pathname.includes('/api/update')) {
  // Handle webhook update request
  console.log('📡 Webhook update request received');
  // Implementation depends on server environment
}

console.log('🎮 Game Website Script Loaded');
console.log('📡 API Endpoint:', CONFIG.apiEndpoint);
console.log('🔄 Auto-update interval:', CONFIG.autoUpdateInterval / 1000, 'seconds');
