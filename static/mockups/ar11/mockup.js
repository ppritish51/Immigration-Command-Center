/* USCIS AR-11 Mockup — Shared Logic */

// ── US States Dropdown ──
const US_STATES = [
  ['', 'Select a state...'],
  ['AL','Alabama'],['AK','Alaska'],['AZ','Arizona'],['AR','Arkansas'],
  ['CA','California'],['CO','Colorado'],['CT','Connecticut'],['DE','Delaware'],
  ['DC','District of Columbia'],['FL','Florida'],['GA','Georgia'],['HI','Hawaii'],
  ['ID','Idaho'],['IL','Illinois'],['IN','Indiana'],['IA','Iowa'],
  ['KS','Kansas'],['KY','Kentucky'],['LA','Louisiana'],['ME','Maine'],
  ['MD','Maryland'],['MA','Massachusetts'],['MI','Michigan'],['MN','Minnesota'],
  ['MS','Mississippi'],['MO','Missouri'],['MT','Montana'],['NE','Nebraska'],
  ['NV','Nevada'],['NH','New Hampshire'],['NJ','New Jersey'],['NM','New Mexico'],
  ['NY','New York'],['NC','North Carolina'],['ND','North Dakota'],['OH','Ohio'],
  ['OK','Oklahoma'],['OR','Oregon'],['PA','Pennsylvania'],['RI','Rhode Island'],
  ['SC','South Carolina'],['SD','South Dakota'],['TN','Tennessee'],['TX','Texas'],
  ['UT','Utah'],['VT','Vermont'],['VA','Virginia'],['WA','Washington'],
  ['WV','West Virginia'],['WI','Wisconsin'],['WY','Wyoming'],
  ['AS','American Samoa'],['GU','Guam'],['MP','Northern Mariana Islands'],
  ['PR','Puerto Rico'],['VI','U.S. Virgin Islands']
];

function populateStateDropdowns() {
  document.querySelectorAll('select[data-states]').forEach(function(sel) {
    US_STATES.forEach(function(s) {
      var opt = document.createElement('option');
      opt.value = s[0];
      opt.textContent = s[1];
      sel.appendChild(opt);
    });
  });
}

// ── Session Storage ──
function saveFormData() {
  var data = {};
  document.querySelectorAll('input, select, textarea').forEach(function(el) {
    if (el.id) {
      data[el.id] = el.type === 'checkbox' ? el.checked : el.value;
    }
  });
  sessionStorage.setItem('ar11_data', JSON.stringify(data));
}

function loadFormData() {
  var raw = sessionStorage.getItem('ar11_data');
  if (!raw) return;
  var data = JSON.parse(raw);
  Object.keys(data).forEach(function(id) {
    var el = document.getElementById(id);
    if (!el) return;
    if (el.type === 'checkbox') {
      el.checked = data[id];
    } else {
      el.value = data[id];
    }
  });
}

function getFormData() {
  var raw = sessionStorage.getItem('ar11_data');
  return raw ? JSON.parse(raw) : {};
}

// ── Validation ──
function validateRequired() {
  var valid = true;
  document.querySelectorAll('[required]').forEach(function(el) {
    var errEl = el.parentElement.querySelector('.error-msg');
    if (!el.value || !el.value.trim()) {
      el.classList.add('error');
      if (errEl) errEl.style.display = 'block';
      valid = false;
    } else {
      el.classList.remove('error');
      if (errEl) errEl.style.display = 'none';
    }
  });
  return valid;
}

// ── Receipt Number Dynamic Fields ──
var receiptCount = 1;
var MAX_RECEIPTS = 5;

function addReceiptField() {
  if (receiptCount >= MAX_RECEIPTS) return;
  receiptCount++;
  var li = document.createElement('li');
  li.innerHTML =
    '<div class="form-group">' +
      '<label for="receiptNumber' + receiptCount + '">Receipt Number ' + receiptCount + '</label>' +
      '<input type="text" id="receiptNumber' + receiptCount + '" placeholder="e.g., WAC-XX-XXX-XXXXX">' +
    '</div>';
  var list = document.getElementById('receiptList');
  if (list) list.appendChild(li);
  if (receiptCount >= MAX_RECEIPTS) {
    var btn = document.getElementById('addReceiptBtn');
    if (btn) btn.style.display = 'none';
  }
}

// ── Review Page Renderer ──
function renderReview() {
  var data = getFormData();

  function setText(id, val) {
    var el = document.getElementById(id);
    if (el) el.textContent = val || '—';
  }

  setText('rev-lastName', data.lastName);
  setText('rev-firstName', data.firstName);
  setText('rev-middleName', data.middleName);
  setText('rev-dob', data.dob);
  setText('rev-aNumber', data.aNumber);

  setText('rev-newStreet', data.newStreet);
  setText('rev-newCity', data.newCity);
  setText('rev-newState', data.newState);
  setText('rev-newZip', data.newZip);

  setText('rev-oldStreet', data.oldStreet);
  setText('rev-oldCity', data.oldCity);
  setText('rev-oldState', data.oldState);
  setText('rev-oldZip', data.oldZip);

  // Receipt numbers
  var receipts = [];
  for (var i = 1; i <= MAX_RECEIPTS; i++) {
    if (data['receiptNumber' + i]) receipts.push(data['receiptNumber' + i]);
  }
  setText('rev-receipts', receipts.join(', ') || '—');
}

// ── Confirmation Number Generator ──
function generateConfirmationNumber() {
  function rand4() {
    return Math.floor(1000 + Math.random() * 9000);
  }
  return 'COA-' + rand4() + '-' + rand4();
}

// ── Init ──
document.addEventListener('DOMContentLoaded', function() {
  populateStateDropdowns();
});
