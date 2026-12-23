// app.js - Core interactivity for Puzzle Master Hub
// This is a minimal implementation that provides view switching and simple placeholder puzzle generators.

document.addEventListener('DOMContentLoaded', () => {
  const navButtons = document.querySelectorAll('.nav-btn');
  const views = document.querySelectorAll('.game-view');
  const gameTitle = document.getElementById('current-game-name');
  const gameDesc = document.getElementById('game-description');

  const descriptions = {
    sudoku: 'Fill the 9x9 grid so every row, column, and 3x3 box contains digits 1-9 without repeating.',
    kenken: 'Place numbers in the grid so each cage satisfies its target and operation.',
    mathmaze: 'Navigate from START to GOAL, picking numbers and operations to hit the target total.',
    crossmath: 'Fill missing numbers to satisfy all horizontal and vertical equations simultaneously.',
    pinball: 'Watch the ball bounce off hidden bumpers! Place bumpers to recreate the trajectory.'
  };

  function switchGame(game) {
    // Update active button
    navButtons.forEach(btn => btn.classList.toggle('active', btn.dataset.game === game));
    // Show corresponding view
    views.forEach(v => v.classList.toggle('active', v.id === `${game}-view`));
    // Update header
    gameTitle.textContent = btnLabel(game);
    gameDesc.textContent = descriptions[game] || '';
    // Initialize game if needed
    if (game === 'sudoku') initSudoku();
    else if (game === 'kenken') initKenKen();
    else if (game === 'mathmaze') initMathMaze();
    else if (game === 'crossmath') initCrossMath();
    else if (game === 'pinball') initPinball();
  }

  function btnLabel(game) {
    const map = {sudoku: 'Sudoku', kenken: 'KenKen', mathmaze: 'Math Maze', crossmath: 'Cross Math', pinball: 'Pinball Recall'};
    return map[game] || '';
  }

  navButtons.forEach(btn => {
    btn.addEventListener('click', () => switchGame(btn.dataset.game));
  });

  // ---------- Sudoku ----------
  function initSudoku() {
    const grid = document.getElementById('sudoku-grid');
    if (!grid) return;
    // Simple empty grid for demo – real generator can be added later
    grid.innerHTML = '';
    for (let i = 0; i < 81; i++) {
      const cell = document.createElement('div');
      cell.className = 'sudoku-cell';
      cell.dataset.idx = i;
      cell.addEventListener('click', () => selectCell(cell));
      grid.appendChild(cell);
    }
  }

  let selectedCell = null;
  function selectCell(cell) {
    if (selectedCell) selectedCell.classList.remove('selected');
    selectedCell = cell;
    cell.classList.add('selected');
  }

  const numpad = document.getElementById('sudoku-numpad');
  if (numpad) {
    numpad.addEventListener('click', e => {
      if (!selectedCell) return showToast('Select a cell first.', 'error');
      const val = e.target.dataset.val;
      if (!val) return;
      if (val === 'clear') {
        selectedCell.textContent = '';
      } else {
        selectedCell.textContent = val;
      }
    });
  }

  // ---------- KenKen (placeholder) ----------
  function initKenKen() {
    const grid = document.getElementById('kenken-grid');
    if (!grid) return;
    grid.innerHTML = '';
    const size = 4; // 4x4 demo
    for (let i = 0; i < size * size; i++) {
      const cell = document.createElement('div');
      cell.className = 'kenken-cell';
      cell.dataset.idx = i;
      cell.addEventListener('click', () => selectKenKenCell(cell));
      grid.appendChild(cell);
    }
    // Simple cage data could be added here.
  }

  function selectKenKenCell(cell) {
    // reuse selectedCell variable
    if (selectedCell) selectedCell.classList.remove('selected');
    selectedCell = cell;
    cell.classList.add('selected');
  }

  const kenkenNumpad = document.getElementById('kenken-numpad');
  if (kenkenNumpad) {
    kenkenNumpad.addEventListener('click', e => {
      if (!selectedCell) return showToast('Select a KenKen cell first.', 'error');
      const val = e.target.dataset.val;
      if (!val) return;
      if (val === 'clear') selectedCell.textContent = '';
      else selectedCell.textContent = val;
    });
  }

  // ---------- Math Maze (placeholder) ----------
  function initMathMaze() {
    const grid = document.getElementById('mathmaze-grid');
    if (!grid) return;
    const rows = 10, cols = 10;
    grid.innerHTML = '';
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const cell = document.createElement('div');
        cell.className = 'maze-cell';
        // Randomly place walls for demo
        if (Math.random() < 0.15) cell.classList.add('wall');
        grid.appendChild(cell);
      }
    }
    document.getElementById('maze-target').textContent = Math.floor(Math.random() * 100) + 10;
    document.getElementById('maze-current').textContent = '0';
  }

  // ---------- Cross Math (placeholder) ----------
  function initCrossMath() {
    const grid = document.getElementById('crossmath-grid');
    if (!grid) return;
    grid.innerHTML = '';
    // Simple 3x3 grid with some prefilled hints
    const hints = [
      {pos: 0, value: '5'},
      {pos: 4, value: '7'},
      {pos: 8, value: '2'}
    ];
    for (let i = 0; i < 9; i++) {
      const cell = document.createElement('div');
      cell.className = 'crossmath-cell';
      const hint = hints.find(h => h.pos === i);
      if (hint) {
        cell.textContent = hint.value;
        cell.classList.add('given');
      } else {
        cell.addEventListener('click', () => selectCrossMathCell(cell));
      }
      grid.appendChild(cell);
    }
  }

  function selectCrossMathCell(cell) {
    if (selectedCell) selectedCell.classList.remove('selected');
    selectedCell = cell;
    cell.classList.add('selected');
  }

  // ---------- Pinball Recall (placeholder) ----------
  function initPinball() {
    const canvas = document.getElementById('pinball-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    // Simple animation placeholder
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--pinball-ball');
    ctx.beginPath();
    ctx.arc(250, 250, 10, 0, Math.PI * 2);
    ctx.fill();
  }

  // ---------- Toast helper ----------
  function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast show ${type}`;
    setTimeout(() => toast.classList.remove('show'), 3000);
  }

  // Initialize default view
  switchGame('sudoku');
});
