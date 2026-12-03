/* LustScript Docs — Copy, Open in Playground, TOC Sync, Quick Search */
(function () {
  'use strict';

  const rootPrefix = document.documentElement.dataset.root || './';

  function base64UrlEncode(bytes) {
    let bin = '';
    for (let i = 0; i < bytes.length; i++) {
      bin += String.fromCharCode(bytes[i]);
    }
    return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/g, '');
  }

  async function encodeSnippetForUrl(code) {
    const rawBytes = new TextEncoder().encode(code);
    if (typeof CompressionStream === 'function') {
      try {
        const cs = new CompressionStream('deflate-raw');
        const writer = cs.writable.getWriter();
        writer.write(rawBytes);
        writer.close();
        const compressed = new Uint8Array(await new Response(cs.readable).arrayBuffer());
        return 'z:' + base64UrlEncode(compressed);
      } catch (_err) {
        // fallback to plain base64url
      }
    }
    return 'b:' + base64UrlEncode(rawBytes);
  }

  // Copy & Run buttons inside code blocks
  document.addEventListener('click', async (event) => {
    const copyBtn = event.target.closest('[data-action="copy-code"]');
    if (copyBtn) {
      const block = copyBtn.closest('.code-block');
      const codeEl = block && block.querySelector('pre code');
      if (!codeEl) return;
      try {
        await navigator.clipboard.writeText(codeEl.textContent || '');
        const original = copyBtn.textContent;
        copyBtn.textContent = '복사됨 ✓';
        setTimeout(() => {
          copyBtn.textContent = original;
        }, 1400);
      } catch (_err) {
        copyBtn.textContent = '복사 실패';
      }
      return;
    }

    const runBtn = event.target.closest('[data-action="run-code"]');
    if (runBtn) {
      const block = runBtn.closest('.code-block');
      const codeEl = block && block.querySelector('pre code');
      if (!codeEl) return;
      const code = (codeEl.textContent || '').replace(/\n$/, '');
      const encoded = await encodeSnippetForUrl(code);
      const targetUrl = `${rootPrefix}playground/#code=${encodeURIComponent(encoded)}&autorun=1`;
      if (event.ctrlKey || event.metaKey) {
        window.open(targetUrl, '_blank', 'noopener');
      } else {
        window.location.href = targetUrl;
      }
    }
  });

  // Mobile sidebar drawer
  const menuBtn = document.getElementById('menu-toggle');
  const backdrop = document.getElementById('sidebar-backdrop');
  function closeSidebar() {
    document.body.classList.remove('sidebar-open');
  }
  if (menuBtn) {
    menuBtn.addEventListener('click', () => {
      document.body.classList.toggle('sidebar-open');
    });
  }
  if (backdrop) {
    backdrop.addEventListener('click', closeSidebar);
  }

  // Right-side TOC active heading tracking
  const tocLinks = Array.from(document.querySelectorAll('.toc-link'));
  if (tocLinks.length > 0 && 'IntersectionObserver' in window) {
    const headingEls = tocLinks
      .map((a) => document.getElementById(decodeURIComponent((a.getAttribute('href') || '').slice(1))))
      .filter(Boolean);

    const byId = new Map(
      tocLinks.map((a) => [decodeURIComponent((a.getAttribute('href') || '').slice(1)), a])
    );

    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            tocLinks.forEach((l) => l.classList.remove('active'));
            const match = byId.get(entry.target.id);
            if (match) match.classList.add('active');
            break;
          }
        }
      },
      { rootMargin: '-72px 0px -70% 0px', threshold: 0 }
    );

    headingEls.forEach((el) => observer.observe(el));
  }

  // Quick Search Modal (Ctrl+K or /)
  const searchTrigger = document.getElementById('search-trigger');
  const searchBackdrop = document.getElementById('search-backdrop');
  const searchInput = document.getElementById('search-input');
  const searchResults = document.getElementById('search-results');
  let searchIndex = null;
  let selectedIdx = 0;

  async function ensureSearchIndex() {
    if (searchIndex) return searchIndex;
    try {
      const resp = await fetch(`${rootPrefix}search-index.json`);
      searchIndex = await resp.json();
    } catch (_err) {
      searchIndex = [];
    }
    return searchIndex;
  }

  function escapeHtml(s) {
    return s
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function renderResults(query) {
    if (!searchResults || !searchIndex) return;
    const q = query.trim().toLowerCase();
    const matches = q
      ? searchIndex
          .filter(
            (item) =>
              item.title.toLowerCase().includes(q) ||
              item.pageTitle.toLowerCase().includes(q) ||
              (item.keywords || '').toLowerCase().includes(q)
          )
          .slice(0, 18)
      : searchIndex.filter((item) => item.level <= 2).slice(0, 12);

    selectedIdx = 0;
    if (matches.length === 0) {
      searchResults.innerHTML = `<div class="search-empty">"${escapeHtml(query)}"에 해당하는 문서 항목이 없습니다.</div>`;
      return;
    }

    searchResults.innerHTML = matches
      .map(
        (item, idx) => `
          <a class="search-item${idx === 0 ? ' selected' : ''}" href="${rootPrefix}${item.url}">
            <span class="search-item-title">${escapeHtml(item.title)}</span>
            <span class="search-item-meta">${escapeHtml(item.pageTitle)}</span>
          </a>
        `
      )
      .join('');
  }

  async function openSearch() {
    if (!searchBackdrop || !searchInput) return;
    searchBackdrop.classList.add('open');
    await ensureSearchIndex();
    renderResults(searchInput.value);
    setTimeout(() => searchInput.focus(), 10);
  }

  function closeSearch() {
    if (!searchBackdrop) return;
    searchBackdrop.classList.remove('open');
  }

  if (searchTrigger) searchTrigger.addEventListener('click', openSearch);
  if (searchBackdrop) {
    searchBackdrop.addEventListener('click', (e) => {
      if (e.target === searchBackdrop) closeSearch();
    });
  }
  if (searchInput) {
    searchInput.addEventListener('input', () => renderResults(searchInput.value));
    searchInput.addEventListener('keydown', (e) => {
      const items = Array.from(searchResults.querySelectorAll('.search-item'));
      if (e.key === 'Escape') {
        closeSearch();
        return;
      }
      if (!items.length) return;
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        selectedIdx = (selectedIdx + 1) % items.length;
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        selectedIdx = (selectedIdx - 1 + items.length) % items.length;
      } else if (e.key === 'Enter') {
        e.preventDefault();
        items[selectedIdx].click();
        return;
      } else {
        return;
      }
      items.forEach((el, i) => el.classList.toggle('selected', i === selectedIdx));
      items[selectedIdx].scrollIntoView({ block: 'nearest' });
    });
  }

  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (searchBackdrop && searchBackdrop.classList.contains('open')) {
        closeSearch();
      } else {
        openSearch();
      }
    } else if (
      e.key === '/' &&
      document.activeElement &&
      !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)
    ) {
      e.preventDefault();
      openSearch();
    } else if (e.key === 'Escape') {
      closeSearch();
      closeSidebar();
    }
  });
})();
