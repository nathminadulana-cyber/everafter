import copy
import json
import shutil
import uuid
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote, urlparse


ROOT = Path(__file__).resolve().parent
INVITATIONS = ROOT / "invitations"
INVITATIONS.mkdir(exist_ok=True)


def format_time(value):
    if not value:
        return "Time to be announced"
    try:
        hour, minute = value.split(":")[:2]
        hour = int(hour)
        suffix = "PM" if hour >= 12 else "AM"
        hour = hour % 12 or 12
        return f"{hour}:{minute} {suffix}"
    except Exception:
        return value


def generated_script(design):
    script = r"""
<script>
(function () {
  function data() {
    var element = document.getElementById("invitation-generated-data");
    if (!element) return {};
    try { return JSON.parse(element.textContent); } catch (error) { return {}; }
  }
  function esc(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, function (char) {
      return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char];
    });
  }
  function setText(selectors, text) {
    if (!text) return;
    document.querySelectorAll(selectors).forEach(function (node) {
      node.textContent = text;
    });
  }
  function formatDate(value) {
    var date = new Date(value);
    if (Number.isNaN(date.getTime())) return value || "";
    return new Intl.DateTimeFormat(undefined, {day:"numeric", month:"long", year:"numeric"}).format(date);
  }
  var d = data();
  var names = d.names || "";
  var venue = d.venue || "";
  var dateText = formatDate(d.date);
  document.title = names ? names + " | Personalized Invitation" : document.title;
  setText("h1", names);
"""
    if script:
        script += r"""
  var messageNodes = document.querySelectorAll(".intro p, .hero-content > p:last-of-type, .invite-message");
  if (d.msg) messageNodes.forEach(function (node) { node.textContent = d.msg; });
"""
    if design == "classic":
        script += r"""
  var nameHeading = document.querySelector(".hero-content h1");
  if (nameHeading && names) nameHeading.innerHTML = names.split(/\\s*[&]\\s*/).map(esc).join(' <span class="ampersand">&amp;</span> ');
  setText("#hero-date, .date-line", dateText);
  setText("#hero-venue, .venue, #location-text, .location > p", venue);
  var footer = document.querySelector("footer");
  if (footer && names) footer.innerHTML = dateText + (venue ? " · " + esc(venue) : "") + '<span class="credit">Created by Dulana Nethmina</span>';
  var schedule = document.querySelector("#event-schedule, .schedule");
  if (schedule && Array.isArray(d.schedule)) {
    schedule.replaceChildren();
    d.schedule.forEach(function (event) {
      var article = document.createElement("article"); article.className = "event";
      var time = document.createElement("time"); time.textContent = event.time ? formatTime(event.time) : "Time to be announced";
      var line = document.createElement("div"); line.className = "event-line";
      var details = document.createElement("div");
      var title = document.createElement("h3"); title.textContent = event.title || "";
      var place = document.createElement("p"); place.textContent = venue;
      details.append(title, place); article.append(time, line, details); schedule.append(article);
    });
  }
  var mapFrame = document.querySelector("#location-map, .location-map iframe");
  var mapLink = document.querySelector("#map-link, .map-link");
  if (d.map && d.map.includes("maps") && mapFrame) mapFrame.src = d.map.replace(/output=[^&]*/, "output=embed");
  if (d.map && mapLink) mapLink.href = d.map;
"""
    elif design == "kandyan":
        script += r"""
  var nameHeading = document.querySelector("#couple-names");
  if (nameHeading && names) nameHeading.innerHTML = names.split(/\\s*[&]\\s*|\\s+and\\s+/i).map(esc).join(' <span class="ampersand">&amp;</span> ');
  setText(".family-note", "The families of " + names + " thank you for your love, blessings, and presence.");
  setText("#footer-names, .signature", names);
  setText("#venue-name, .venue-info h3", venue);
  setText("#venue-address, .venue-info > p:last-of-type", venue);
  var timeline = document.querySelector("#event-schedule, .timeline");
  if (timeline && Array.isArray(d.schedule)) {
    timeline.replaceChildren();
    d.schedule.forEach(function (event) {
      var article = document.createElement("article"); article.className = "event reveal-event is-visible";
      var time = document.createElement("time"); time.textContent = event.time ? formatTime(event.time) : "Time to be announced";
      var details = document.createElement("div");
      var title = document.createElement("h3"); title.textContent = event.title || "";
      var note = document.createElement("p"); note.textContent = venue;
      details.append(title, note); article.append(time, details); timeline.append(article);
    });
  }
  var venueMap = document.querySelector("#venue-map, .map-frame iframe");
  var directions = document.querySelector("#venue-directions, .venue-info .button");
  if (venueMap) venueMap.src = d.map && d.map.includes("maps") ? d.map.replace(/output=[^&]*/, "output=embed") : "https://maps.google.com/maps?q=" + encodeURIComponent(venue) + "&z=14&output=embed";
  if (directions) directions.href = d.map || "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(venue);
"""
    else:
        script += r"""
  var nameHeading = document.querySelector(".couple-names");
  if (nameHeading && names) nameHeading.innerHTML = names.split(/\\s*[&]\\s*|\\s+and\\s+/i).map(esc).join(" <span>&amp;</span> ");
  var message = document.querySelector(".invite-message");
  if (!message) {
    message = document.createElement("p");
    message.className = "invite-message";
    var intro = document.querySelector(".couple-intro");
    if (intro) intro.append(message);
  }
  if (d.msg) message.textContent = d.msg;
  var eventList = document.querySelector(".event-list");
  if (eventList && Array.isArray(d.schedule)) {
    eventList.replaceChildren();
    d.schedule.forEach(function (event) {
      var item = document.createElement("li"); item.className = "event-item";
      var nameNode = document.createElement("span"); nameNode.className = "event-name"; nameNode.textContent = event.title || "";
      var timeNode = document.createElement("span"); timeNode.className = "event-time"; timeNode.textContent = event.time ? formatTime(event.time) : "Time to be announced";
      item.append(nameNode, timeNode); eventList.append(item);
    });
  }
  var locationCard = document.querySelector("#venueMapCard");
  if (locationCard) locationCard.dataset.location = venue;
  var locationText = document.querySelector("#venueLocationText");
  if (locationText) locationText.textContent = venue;
"""
    script += r"""
  if (d.theme === "rose") document.documentElement.style.setProperty("--gold", "#c49a78");
  if (d.theme === "emerald") document.documentElement.style.setProperty("--gold", "#15563c");
  if (Array.isArray(d.photos)) {
    d.photos.forEach(function (photo, index) {
      var images = document.querySelectorAll("img");
      if (images[index] && photo.dataUrl) images[index].src = photo.dataUrl;
    });
  }
  window.addEventListener("message", function (event) {
    if (!event.data || event.data.type !== "invitation-photos") return;
    var photos = event.data.photos || [];
    var images = document.querySelectorAll("img");
    photos.forEach(function (photo, index) { if (images[index] && photo.dataUrl) images[index].src = photo.dataUrl; });
  });
  function formatTime(value) {
    if (!value) return "Time to be announced";
    var parts = value.split(":");
    var hour = Number(parts[0]);
    var suffix = hour >= 12 ? "PM" : "AM";
    return (hour % 12 || 12) + ":" + (parts[1] || "00") + " " + suffix;
  }
}());
</script>
"""
    return script


class InvitationHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if urlparse(self.path).path != "/api/create":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self.send_error(400, "Invalid JSON")
            return

        design = payload.get("design")
        sources = {
            "classic": (ROOT / "wedding invitation 1", "index.html"),
            "kandyan": (ROOT / "wedding invitation 2", "index.HTML"),
            "watercolor": (ROOT / "wedding invitation 3", "index4.html"),
        }
        if design not in sources:
            self.send_error(400, "Unknown design")
            return

        source_dir, source_name = sources[design]
        base_name = "".join(ch.lower() if ch.isalnum() else "-" for ch in (payload.get("names") or "invitation")).strip("-")
        base_name = "-".join(filter(None, base_name.split("-")))[:50] or "invitation"
        folder_name = f"{base_name}-{uuid.uuid4().hex[:8]}"
        target = INVITATIONS / folder_name
        shutil.copytree(source_dir, target)

        html_path = target / source_name
        html = html_path.read_text(encoding="utf-8")
        data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
        injection = '<script type="application/json" id="invitation-generated-data">' + data_json + '</script>\n' + generated_script(design)
        if "</body>" in html.lower():
            lower = html.lower()
            index = lower.rfind("</body>")
            html = html[:index] + injection + html[index:]
        else:
            html += injection
        html_path.write_text(html, encoding="utf-8")

        url = f"/invitations/{folder_name}/{source_name}"
        response = json.dumps({"url": url, "folder": f"invitations/{folder_name}"}, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.flush()
        self.wfile.write(response)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 4173), InvitationHandler)
    print("Invitation creator running at http://127.0.0.1:4173")
    server.serve_forever()
