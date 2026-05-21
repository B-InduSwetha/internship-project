/* nav.js — inject shared navbar + footer */
(function() {
  const path = window.location.pathname.split('/').pop() || 'index.html';

  const navHTML = `
  <div class="topbar">
    <span>🇮🇳 Government of Telangana — Smart Governance & Public Services · Domain 15</span>
    <div class="topbar-links">
      <a href="#">Help</a>
      <a href="#">Helpline: 040-2345-6789</a>
      <a href="#">हिंदी</a> <a href="#">తెలుగు</a>
    </div>
  </div>
  <nav class="navbar">
    <div class="nav-inner">
      <a href="index.html" class="nav-brand">
        <div class="nav-emblem">🏛</div>
        <div class="nav-brand-text">
          <strong>NagarikSeva</strong>
          <span>Digital Governance Portal</span>
        </div>
      </a>
      <div class="nav-links">
        <a href="index.html" class="nav-link" data-page="index.html">Home</a>
        <a href="services.html" class="nav-link" data-page="services.html">Services</a>
        <a href="grievance.html" class="nav-link" data-page="grievance.html">Grievances</a>
        <a href="opendata.html" class="nav-link" data-page="opendata.html">Open Data</a>
        <a href="dashboard.html" class="nav-link" data-page="dashboard.html">Dashboard</a>
        <a href="services.html" class="nav-cta">Apply Now</a>
      </div>
    </div>
  </nav>`;

  const footerHTML = `
  <footer>
    <div class="footer-top">
      <div class="footer-brand">
        <h3>NagarikSeva</h3>
        <p>Smart Governance & Public Services Portal.<br>Domain 15 — Internship Project 2025.<br>Powered by Flask + SQLite.</p>
      </div>
      <div>
        <h4>Services</h4>
        <ul>
          <li><a href="services.html">Permits & Licenses</a></li>
          <li><a href="services.html">Tax Payments</a></li>
          <li><a href="services.html">Certificates</a></li>
          <li><a href="services.html">Track Application</a></li>
        </ul>
      </div>
      <div>
        <h4>Citizens</h4>
        <ul>
          <li><a href="grievance.html">File Complaint</a></li>
          <li><a href="grievance.html">Track Grievance</a></li>
          <li><a href="opendata.html">Open Data</a></li>
          <li><a href="dashboard.html">Dashboard</a></li>
        </ul>
      </div>
      <div>
        <h4>About</h4>
        <ul>
          <li><a href="#">Privacy Policy</a></li>
          <li><a href="#">Terms of Use</a></li>
          <li><a href="#">RTI Information</a></li>
          <li><a href="#">Contact Us</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© 2025 NagarikSeva · Smart Governance Portal · Domain 15 Internship Project</span>
      <span>Government of Telangana (Demo) 🇮🇳</span>
    </div>
  </footer>
  <div class="toast" id="toast"></div>`;

  document.body.insertAdjacentHTML('afterbegin', navHTML);
  document.body.insertAdjacentHTML('beforeend', footerHTML);

  // Set active nav
  document.querySelectorAll('.nav-link[data-page]').forEach(a => {
    if (a.dataset.page === path) a.classList.add('active');
  });
})();
