# chips_lottery_app.py
# 
#
# Run in the terminal() inside the folder you are working on:

#   If not installed in the folder, install Flask with the command: pip install flask 
#  Run: python chips_lottery_app.py / and then follow the link generated there
#
# Open in browser: http://127.0.0.1:5000

from flask import Flask, request, redirect, url_for, render_template_string, session, flash
import random

app = Flask(__name__)
# required for session & flash
app.secret_key = "lottery_project"

# -------------------------
# HTML base (inline for single-file app)
# Fully dark theme with high contrast for readability.
# -------------------------
BASE_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Chips Lottery Simulator</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <!-- Bootstrap CSS -->
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
  <style>
    /* Dark-mode palette */
    :root{
      --bg: #0b0b0d;        /* page background */
      --card: #151516;      /* card background */
      --muted: #9aa4b2;     /* muted labels */
      --accent: #00e0c6;    /* bright teal accent */
      --accent-dark: #00bfa1;
      --text: #f2f7fb;      /* primary text */
      --panel: #1e1e20;     /* panels */
      --danger: #ff5c6c;    /* errors */
      --success: #4ce28a;   /* success */
    }

    html, body { height: 100%; }
    body { background: linear-gradient(180deg,var(--bg), #071020); color: var(--text); font-family: system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; }

    .container { padding-top: 36px; max-width: 980px; }
    h1, h5 { color: var(--text); }
    p, label, li { color: var(--text); }

    .card { background: linear-gradient(180deg,var(--card), #0f0f11); border: 1px solid rgba(255,255,255,0.03); border-radius: 12px; box-shadow: 0 6px 18px rgba(0,0,0,0.6); }
    .card p, .card label { color: #d9e6ef; }

    input.form-control, textarea.form-control, select.form-select { background: #0e1113; color: var(--text); border: 1px solid rgba(255,255,255,0.04); }
    input.form-control:focus, textarea.form-control:focus, select.form-select:focus { box-shadow: 0 0 0 3px rgba(0,224,198,0.08); border-color: var(--accent); }

    .btn-primary { background: linear-gradient(90deg, var(--accent), var(--accent-dark)); border: none; color: #042023; font-weight: 600; }
    .btn-primary:hover { filter: brightness(1.02); transform: translateY(-1px); }
    .btn-outline-primary { color: var(--accent); border-color: rgba(255,255,255,0.06); }
    .btn-outline-secondary { color: var(--muted); border-color: rgba(255,255,255,0.04); }

    .lead { color: #cfeef0; }
    .small-mono { font-family: monospace; font-size: .9rem; color: #e6f4f3; }

    .alert { background: rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.03); color: var(--text); }
    .alert-danger { background: linear-gradient(180deg, rgba(255,0,0,0.06), rgba(255,0,0,0.03)); border-color: rgba(255,0,0,0.14); }
    .alert-success { background: linear-gradient(180deg, rgba(0,255,140,0.05), rgba(0,255,140,0.02)); border-color: rgba(0,255,140,0.12); }

    footer { margin-top: 26px; color: var(--muted); }

    @media (max-width: 576px) {
      .container { padding-left: 12px; padding-right: 12px; }
    }

    .modal-content { background: linear-gradient(180deg,var(--card), #0b0b0c); color: var(--text); border: 1px solid rgba(255,255,255,0.04); }
    .modal .btn-close { filter: invert(1); }
  </style>
</head>
<body>
  <div class="container">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <div>
        <h1 class="h4">Chips Lottery Simulator</h1>
        <div style="color:var(--muted); font-size:0.9rem">Customize prizes, preferences, and run fair draws</div>
      </div>
      <div class="d-flex gap-2">
        <a class="btn btn-primary btn-sm" href="/setup">Start a new simulation</a>
        <a class="btn btn-outline-secondary btn-sm" href="/explain">Explain metrics</a>
      </div>
    </div>

    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        {% for category, msg in messages %}
          <div class="alert alert-{{ 'danger' if category=='danger' else ('success' if category=='success' else 'info') }} alert-dismissible fade show" role="alert">
            {{ msg }}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
          </div>
        {% endfor %}
      {% endif %}
    {% endwith %}

    {{ body|safe }}

    <footer>
      <small>Auto-generated participants. Use "Run Again" to re-draw winners quickly for demo purposes.</small>
    </footer>
  </div>
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

# -------------------------
# Page bodies
# -------------------------
INDEX_BODY = """
<div class="card p-3">
  <p class="lead">Welcome — this simulator lets you create a lottery where participants choose one of two prize types (iPhone or Samsung). Use the wizard to set numbers and run a fair draw.</p>
  <div class="d-flex gap-2">
    <a class="btn btn-primary" href="/setup">Start a new simulation</a>
    <a class="btn btn-outline-secondary" href="/explain">Explain metrics</a>
  </div>
</div>
"""

SETUP_BODY = """
<div class="card p-3">
  <h5>Step 1 — Setup</h5>
  <form method="post" action="/setup">
    <div class="row gx-3">
      <div class="mb-3 col-md-4">
        <label class="form-label">Total participants (entries)</label>
        <input type="number" class="form-control" name="total_entries" min="1" value="{{ total_entries }}" required>
      </div>
      <div class="mb-3 col-md-4">
        <label class="form-label">iPhone prizes</label>
        <input type="number" class="form-control" name="num_iphone" min="0" value="{{ num_iphone }}" required>
      </div>
      <div class="mb-3 col-md-4">
        <label class="form-label">Samsung prizes</label>
        <input type="number" class="form-control" name="num_samsung" min="0" value="{{ num_samsung }}" required>
      </div>
    </div>
    <div class="mt-2">
      <button class="btn btn-primary">Next — Preferences</button>
      <a class="btn btn-outline-secondary ms-2" href="/">Cancel</a>
    </div>
  </form>
</div>
"""

# Preferences page (NO modal; we won't block the run even if prizes exceed demand)
PREFERENCES_BODY = """
<div class="card p-3">
  <h5>Step 2 — Preferences</h5>
  <p style="color:var(--muted);">Enter how many participants prefer each prize. The numbers must sum exactly to <strong>{{ total }}</strong>.</p>
  <form method="post" action="/preferences">
    <div class="row gx-3">
      <div class="mb-3 col-md-6">
        <label class="form-label">Number who want iPhone</label>
        <input type="number" class="form-control" name="pref_iphone" min="0" max="{{ total }}" value="{{ pref_iphone }}" required>
      </div>
      <div class="mb-3 col-md-6">
        <label class="form-label">Number who want Samsung</label>
        <input type="number" class="form-control" name="pref_samsung" min="0" max="{{ total }}" value="{{ pref_samsung }}" required>
      </div>
    </div>
    <div class="mt-2">
      <button class="btn btn-success">Run Simulation</button>
      <a class="btn btn-outline-secondary ms-2" href="/setup">Back</a>
    </div>
  </form>
</div>
"""

RESULTS_BODY = """
<div class="card p-3">
  <h5>Step 3 — Results</h5>
  <div class="row">
    <div class="col-md-6">
      <p class="mb-1"><strong>Total participants:</strong> {{ total }}</p>
      <p class="mb-1"><strong>iPhone prizes:</strong> {{ num_iphone }} — <strong>Participants who wanted iPhone:</strong> {{ pref_iphone }}</p>
      <p class="mb-1"><strong>Samsung prizes:</strong> {{ num_samsung }} — <strong>Participants who wanted Samsung:</strong> {{ pref_samsung }}</p>
      <hr>
      <h6 style="color:var(--accent);">Fairness & Satisfaction</h6>
      <div style="display:flex; gap:10px; flex-wrap:wrap;">
        <div style="background:var(--panel); padding:10px; border-radius:8px; min-width:180px;">
          <div style="font-weight:700; color:var(--text)">iPhone winners</div>
          <div style="font-size:1.1rem; color:var(--accent);">{{ winners_iphone|length }}</div>
        </div>
        <div style="background:var(--panel); padding:10px; border-radius:8px; min-width:180px;">
          <div style="font-weight:700; color:var(--text)">Samsung winners</div>
          <div style="font-size:1.1rem; color:var(--accent);">{{ winners_samsung|length }}</div>
        </div>
        <div style="background:var(--panel); padding:10px; border-radius:8px; min-width:220px;">
          <div style="font-weight:700; color:var(--text)">Chance for iPhone-seekers</div>
          <div style="font-size:1.0rem; color:var(--accent);">{{ chance_iphone_percent }}%</div>
        </div>
        <div style="background:var(--panel); padding:10px; border-radius:8px; min-width:220px;">
          <div style="font-weight:700; color:var(--text)">Chance for Samsung-seekers</div>
          <div style="font-size:1.0rem; color:var(--accent);">{{ chance_samsung_percent }}%</div>
        </div>
        <div style="background:var(--panel); padding:10px; border-radius:8px; min-width:220px;">
          <div style="font-weight:700; color:var(--text)">Fairness gap</div>
          <div style="font-size:1.0rem; color:var(--accent);">{{ fairness_gap_percent }}%</div>
        </div>
        <div style="background:var(--panel); padding:10px; border-radius:8px; min-width:220px;">
          <div style="font-weight:700; color:var(--text)">Total satisfaction rate</div>
          <div style="font-size:1.0rem; color:var(--accent);">{{ satisfaction_percent }}%</div>
        </div>
      </div>
    </div>

    <div class="col-md-6">
      <h6 style="color:var(--accent);">Winners — iPhone</h6>
      {% if winners_iphone %}
        <div class="small-mono">{{ winners_iphone|join(', ') }}</div>
      {% else %}
        <p><em>No winners for iPhone.</em></p>
      {% endif %}
      <hr>
      <h6 style="color:var(--accent);">Winners — Samsung</h6>
      {% if winners_samsung %}
        <div class="small-mono">{{ winners_samsung|join(', ') }}</div>
      {% else %}
        <p><em>No winners for Samsung.</em></p>
      {% endif %}
    </div>
  </div>
  <div class="mt-3">
    <a href="/setup" class="btn btn-outline-primary">Run a new simulation (change numbers)</a>
    <a href="/run_again" class="btn btn-primary ms-2">Run Again (same settings)</a>
  </div>
</div>
"""

EXPLAIN_BODY = """
<div class="card p-3">
  <h5>Metrics Explanation (simple)</h5>
  <p><strong>Chance per participant in a group</strong> = (number of prizes for that group) / (number of participants who chose that group).<br>
     Example: 20 iPhone prizes and 200 people who want iPhone → 20/200 = 0.10 → 10% chance.</p>
  <p><strong>Fairness gap</strong> is the absolute difference between the chances of the two groups. Smaller gap = more equal chances.</p>
  <p><strong>Satisfaction rate</strong> = fraction of all participants who get what they wanted (winners are always satisfied if they win their chosen group).</p>
  <p><strong>Expected satisfaction</strong> is the weighted average of group chances.</p>
  <p>All selection inside a group is uniformly random — that is, within iPhone-seekers every person has equal chance.</p>
</div>
"""

# -------------------------
# Helper functions (core logic)
# -------------------------


def safe_int(value, default=0):
    """Convert input to int safely. If conversion fails, return default."""
    try:
        return int(value)
    except Exception:
        return default


def generate_participants(total):
    """Generate participant names quickly: Person 1, Person 2, ..."""
    return [f"Person {i+1}" for i in range(total)]


def draw_winners(group_participants, prize_count):
    """
    Randomly choose winners inside a group.
    - group_participants: list of names
    - prize_count: number of prizes available for that group
    We cannot choose more winners than participants, so we use min().
    """
    if not group_participants:
        return []
    k = min(prize_count, len(group_participants))
    return random.sample(group_participants, k)

# -------------------------
# Routes
# -------------------------


@app.route('/')
def index():
    return render_template_string(BASE_HTML, body=INDEX_BODY)


@app.route('/setup', methods=['GET', 'POST'])
def setup():
    """Step 1: enter total entries and prize counts."""
    if request.method == 'POST':
        total_entries = safe_int(request.form.get('total_entries'), 0)
        num_iphone = safe_int(request.form.get('num_iphone'), 0)
        num_samsung = safe_int(request.form.get('num_samsung'), 0)

        # Basic validation
        if total_entries <= 0:
            flash("Total entries must be a positive integer.", "danger")
            return render_template_string(BASE_HTML, body=render_template_string(SETUP_BODY,
total_entries=total_entries, num_iphone=num_iphone, num_samsung=num_samsung))
        if num_iphone < 0 or num_samsung < 0:
            flash("Prize counts cannot be negative.", "danger")
            return render_template_string(BASE_HTML, body=render_template_string(SETUP_BODY,
             total_entries=total_entries, num_iphone=num_iphone, num_samsung=num_samsung))

        # Save settings in session so they survive redirects
        session['total_entries'] = total_entries
        session['num_iphone'] = num_iphone
        session['num_samsung'] = num_samsung

        # Go to preferences step
        return redirect(url_for('preferences'))
    else:
        # Default values for convenience
        total_entries = session.get('total_entries', 1000)
        num_iphone = session.get('num_iphone', 20)
        num_samsung = session.get('num_samsung', 20)
        return render_template_string(BASE_HTML, body=render_template_string(SETUP_BODY,
                                                                             total_entries=total_entries, num_iphone=num_iphone, num_samsung=num_samsung))


@app.route('/preferences', methods=['GET', 'POST'])
def preferences():
    """Step 2 — enter how many participants prefer each prize (always proceed to run)."""
    total = session.get('total_entries')
    if total is None:
        flash("Please set up the simulation first.", "warning")
        return redirect(url_for('setup'))

    if request.method == 'POST':
        pref_iphone = safe_int(request.form.get('pref_iphone'), -1)
        pref_samsung = safe_int(request.form.get('pref_samsung'), -1)

        # Validate non-negative
        if pref_iphone < 0 or pref_samsung < 0:
            flash("Preference numbers must be non-negative integers.", "danger")
            return render_template_string(BASE_HTML, body=render_template_string(PREFERENCES_BODY,
                                                                                 total=total, pref_iphone=pref_iphone, pref_samsung=pref_samsung))

        # Each group cannot exceed total on its own
        if pref_iphone > total or pref_samsung > total:
            flash(
                "Each preference count must be less than or equal to total participants.", "danger")
            return render_template_string(BASE_HTML, body=render_template_string(PREFERENCES_BODY,
                                                                                 total=total, pref_iphone=pref_iphone, pref_samsung=pref_samsung))

        # Check exact sum equals total entries (strict requirement)
        if pref_iphone + pref_samsung != total:
            flash(
                f"The sum must equal total entries ({total}). You entered {pref_iphone + pref_samsung}.", "danger")
            return render_template_string(BASE_HTML, body=render_template_string(PREFERENCES_BODY,
                                                                                 total=total, pref_iphone=pref_iphone, pref_samsung=pref_samsung))

        # Save preferences
        session['pref_iphone'] = pref_iphone
        session['pref_samsung'] = pref_samsung

        # Inform about leftover prizes, but DO NOT block the run
        num_iphone = session.get('num_iphone', 0)
        num_samsung = session.get('num_samsung', 0)
        leftover_msgs = []
        if num_iphone > pref_iphone:
            leftover_msgs.append(
                f"{num_iphone - pref_iphone} iPhone prize(s) unused")
        if num_samsung > pref_samsung:
            leftover_msgs.append(
                f"{num_samsung - pref_samsung} Samsung prize(s) unused")
        if leftover_msgs:
            flash("Leftover prizes will remain unused this run: " +
                  "; ".join(leftover_msgs) + ".", "info")

        # Always proceed to the draw
        return redirect(url_for('run_simulation'))

    else:
        # show current defaults (if any)
        pref_iphone = session.get('pref_iphone', 0)
        pref_samsung = session.get('pref_samsung', 0)
        return render_template_string(BASE_HTML, body=render_template_string(PREFERENCES_BODY,
                                                                             total=total, pref_iphone=pref_iphone, pref_samsung=pref_samsung))


@app.route('/run_simulation')
def run_simulation():
    """Perform the random draws and compute metrics, then show results."""
    # Retrieve saved settings from session
    total = session.get('total_entries')
    num_iphone = session.get('num_iphone')
    num_samsung = session.get('num_samsung')
    pref_iphone = session.get('pref_iphone')
    pref_samsung = session.get('pref_samsung')

    # Safety check
    if any(v is None for v in (total, num_iphone, num_samsung, pref_iphone, pref_samsung)):
        flash("Simulation settings are incomplete. Start again.", "warning")
        return redirect(url_for('setup'))

    # Generate participants and split into two groups by preference.
    participants = generate_participants(total)
    # We'll assign the first pref_iphone participants to the iphone group, next to samsung.
    iphone_group = participants[:pref_iphone]
    samsung_group = participants[pref_iphone: pref_iphone + pref_samsung]

    # Draw winners inside each group (equal chance).
    winners_iphone = draw_winners(iphone_group, num_iphone)
    winners_samsung = draw_winners(samsung_group, num_samsung)

    # Compute metrics:
    chance_iphone = (min(num_iphone, pref_iphone) /
                     pref_iphone) if pref_iphone > 0 else 0.0
    chance_samsung = (min(num_samsung, pref_samsung) /
                      pref_samsung) if pref_samsung > 0 else 0.0

    # fairness gap: absolute difference in probabilities
    fairness_gap = abs(chance_iphone - chance_samsung)

    # satisfaction rate: total winners / total participants (all winners are satisfied because they won their chosen group)
    total_winners = len(winners_iphone) + len(winners_samsung)
    satisfaction_rate = (total_winners / total) if total > 0 else 0.0

    # expected satisfaction (weighted average of group chances)
    expected_satisfaction = (pref_iphone/total * chance_iphone) + \
        (pref_samsung/total * chance_samsung) if total > 0 else 0.0

    # Store last results in session so 'Run Again' can use same settings
    session['last_results'] = {
        'winners_iphone': winners_iphone,
        'winners_samsung': winners_samsung,
        'chance_iphone': chance_iphone,
        'chance_samsung': chance_samsung,
        'fairness_gap': fairness_gap,
        'satisfaction_rate': satisfaction_rate,
        'expected_satisfaction': expected_satisfaction,
    }

    # Render results page
    return render_template_string(BASE_HTML, body=render_template_string(RESULTS_BODY,
                                                                         total=total,
                                                                         num_iphone=num_iphone,
                                                                         num_samsung=num_samsung,
                                                                         pref_iphone=pref_iphone,
                                                                         pref_samsung=pref_samsung,
                                                                         winners_iphone=sorted(
                                                                             winners_iphone),
                                                                         winners_samsung=sorted(
                                                                             winners_samsung),
                                                                         chance_iphone_percent=round(
                                                                             chance_iphone*100, 3),
                                                                         chance_samsung_percent=round(
                                                                             chance_samsung*100, 3),
                                                                         fairness_gap_percent=round(
                                                                             fairness_gap*100, 3),
                                                                         satisfaction_percent=round(
                                                                             satisfaction_rate*100, 3),
                                                                         expected_satisfaction_percent=round(
                                                                             expected_satisfaction*100, 3)
                                                                         ))


@app.route('/run_again')
def run_again():
    """
    Re-run the lottery with the same settings (useful for quick demos).
    It uses the settings already stored in session and redirects to run_simulation.
    """
    if 'total_entries' not in session:
        flash("No previous simulation found. Please set up a simulation first.", "warning")
        return redirect(url_for('setup'))
    return redirect(url_for('run_simulation'))


@app.route('/explain')
def explain():
    return render_template_string(BASE_HTML, body=EXPLAIN_BODY)


# -------------------------
# Run the app
# -------------------------
if __name__ == '__main__':
    app.run(debug=True)


