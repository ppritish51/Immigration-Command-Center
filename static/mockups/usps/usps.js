/* USPS Tracking Mockup — Logic */

var STORAGE_KEY = 'usps_tracking';

function getTrackingNumber() {
  // Check URL params first
  var params = new URLSearchParams(window.location.search);
  var fromUrl = params.get('tracking');
  if (fromUrl) return fromUrl;
  // Fall back to sessionStorage
  return sessionStorage.getItem(STORAGE_KEY) || '';
}

function saveTrackingNumber(num) {
  sessionStorage.setItem(STORAGE_KEY, num);
}

// Generate fake tracking history
function generateTrackingHistory(trackingNumber) {
  var now = new Date();
  var events = [
    {
      date: formatDateTime(now, -0),
      status: 'Delivered',
      location: 'WASHINGTON, DC 20001',
      detail: 'Delivered, Left In Mailbox'
    },
    {
      date: formatDateTime(now, -2),
      status: 'Out for Delivery',
      location: 'WASHINGTON, DC 20001',
      detail: 'Out for Delivery'
    },
    {
      date: formatDateTime(now, -4),
      status: 'Arrived at Post Office',
      location: 'WASHINGTON, DC 20001',
      detail: 'Arrived at USPS Facility'
    },
    {
      date: formatDateTime(now, -18),
      status: 'In Transit to Next Facility',
      location: 'CAPITOL HEIGHTS, MD 20790',
      detail: 'In Transit to Next Facility'
    },
    {
      date: formatDateTime(now, -36),
      status: 'Arrived at USPS Regional Facility',
      location: 'CAPITOL HEIGHTS MD DISTRIBUTION CENTER',
      detail: 'Arrived at USPS Regional Facility'
    },
    {
      date: formatDateTime(now, -48),
      status: 'In Transit to Next Facility',
      location: 'LINCOLN, NE 68501',
      detail: 'Departed USPS Regional Facility'
    },
    {
      date: formatDateTime(now, -60),
      status: 'Arrived at USPS Regional Facility',
      location: 'LINCOLN NE DISTRIBUTION CENTER',
      detail: 'Arrived at USPS Regional Facility'
    },
    {
      date: formatDateTime(now, -72),
      status: 'USPS in Possession of Item',
      location: 'LINCOLN, NE 68521',
      detail: 'USPS in Possession of Item'
    },
    {
      date: formatDateTime(now, -74),
      status: 'Shipping Label Created',
      location: 'LINCOLN, NE 68521',
      detail: 'Shipping Label Created, USPS Awaiting Item'
    }
  ];

  return events;
}

function formatDateTime(base, hoursOffset) {
  var d = new Date(base.getTime() + hoursOffset * 3600000);
  var months = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  var month = months[d.getMonth()];
  var day = d.getDate();
  var year = d.getFullYear();
  var hour = d.getHours();
  var min = d.getMinutes();
  var ampm = hour >= 12 ? 'pm' : 'am';
  hour = hour % 12 || 12;
  var minStr = min < 10 ? '0' + min : min;
  return month + ' ' + day + ', ' + year + ', ' + hour + ':' + minStr + ' ' + ampm;
}

function renderTrackingResults() {
  var trackingNumber = getTrackingNumber();
  if (!trackingNumber) return;

  // Display tracking number
  var tnDisplay = document.getElementById('trackingNumberDisplay');
  if (tnDisplay) tnDisplay.innerHTML = 'Tracking Number: <strong>' + trackingNumber + '</strong>';

  var events = generateTrackingHistory(trackingNumber);

  // Status banner
  var deliveryStatus = document.getElementById('deliveryStatus');
  if (deliveryStatus) deliveryStatus.textContent = 'Delivered';

  var deliveryDate = document.getElementById('deliveryDate');
  if (deliveryDate) deliveryDate.textContent = events[0].date;

  var deliveryLocation = document.getElementById('deliveryLocation');
  if (deliveryLocation) deliveryLocation.textContent = events[0].location;

  var deliveryMethod = document.getElementById('deliveryMethod');
  if (deliveryMethod) deliveryMethod.textContent = 'Left in Mailbox';

  // Render timeline
  var timeline = document.getElementById('trackingTimeline');
  if (!timeline) return;

  timeline.innerHTML = '';
  events.forEach(function(event, index) {
    var div = document.createElement('div');
    div.className = 'tracking-event';
    div.innerHTML =
      '<div class="event-marker"></div>' +
      '<div class="event-details">' +
        '<div class="event-date">' + event.date + '</div>' +
        '<div class="event-status">' + event.status + '</div>' +
        '<div class="event-location">' + event.location + '</div>' +
      '</div>';
    timeline.appendChild(div);
  });
}
