/* USCIS e-Request Mockup — Shared Logic */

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
var STORAGE_KEY = 'erequest_data';

function saveFormData() {
  var data = {};
  document.querySelectorAll('input, select, textarea').forEach(function(el) {
    if (el.id) {
      if (el.type === 'radio') {
        if (el.checked) data[el.id] = el.value;
      } else if (el.type === 'checkbox') {
        data[el.id] = el.checked;
      } else {
        data[el.id] = el.value;
      }
    }
    // Also save by name for radio groups
    if (el.type === 'radio' && el.name && el.checked) {
      data['radio_' + el.name] = el.value;
    }
  });
  sessionStorage.setItem(STORAGE_KEY, JSON.stringify(data));
}

function loadFormData() {
  var raw = sessionStorage.getItem(STORAGE_KEY);
  if (!raw) return;
  var data = JSON.parse(raw);
  Object.keys(data).forEach(function(id) {
    if (id.startsWith('radio_')) return;
    var el = document.getElementById(id);
    if (!el) return;
    if (el.type === 'checkbox') {
      el.checked = data[id];
    } else if (el.type === 'radio') {
      el.checked = (el.value === data[id]);
    } else {
      el.value = data[id];
    }
  });
}

function getFormData() {
  var raw = sessionStorage.getItem(STORAGE_KEY);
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

// ── Review Page Renderer ──
function renderReview() {
  var data = getFormData();

  function setText(id, val) {
    var el = document.getElementById(id);
    if (el) el.textContent = val || '—';
  }

  setText('rev-inquiryType', data.radio_inquiryType || 'Non-Delivery of Card');
  setText('rev-inquirerType', data.radio_inquirerType || '—');
  setText('rev-receiptNumber', data.receiptNumber);
  setText('rev-formType', data.formType);
  setText('rev-aNumber', data.aNumber);

  setText('rev-contactFirstName', data.contactFirstName);
  setText('rev-contactLastName', data.contactLastName);
  var addrParts = [data.contactStreet, data.contactCity, data.contactState, data.contactZip].filter(Boolean);
  setText('rev-contactAddress', addrParts.join(', '));
  setText('rev-contactPhone', data.contactPhone);
  setText('rev-contactEmail', data.contactEmail);

  setText('rev-firmName', data.firmName);
  setText('rev-g28Filed', data.g28Filed ? 'Yes' : 'No');
}

// ── Confirmation Number Generator ──
function generateConfirmationNumber() {
  function rand4() {
    return Math.floor(1000 + Math.random() * 9000);
  }
  return 'NDC-' + rand4() + '-' + rand4();
}

// ── Init ──
document.addEventListener('DOMContentLoaded', function() {
  populateStateDropdowns();
});
