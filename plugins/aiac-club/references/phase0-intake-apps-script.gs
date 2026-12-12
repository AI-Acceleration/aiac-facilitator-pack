/**
 * AI Acceleration Club — Intake + Post-Session Feedback Handler
 *
 * Single standalone Apps Script project that handles TWO pipelines via one
 * onFormSubmit dispatcher:
 *   1. INTAKE forms (ES, optionally EN) → Intake sheet + intake notification
 *   2. FEEDBACK forms (EN + ES) → Feedback sheet + feedback notification
 *
 * Setup (standalone Apps Script project) — full guide in
 * references/phase0-intake-config.md of the aiac-club plugin:
 *   0. Fill every REPLACE_WITH_… value in CONFIG and TRAINER_FORM_SCHEMA below
 *      (your own sheet, your own forms, your own notification address).
 *      installTriggers and migrateTrainerAttribution refuse to run until you do.
 *   1. Paste this file into the Apps Script project, save. If you do not
 *      have an intake form yet, run `createIntakeFormES` first: it builds one
 *      with the exact question titles mapES expects and logs its ID.
 *   2. Run `migrateTrainerAttribution` once (safe to re-run). It converges the
 *      intake form(s) and the Intake/Feedback sheet headers to the canonical
 *      trainer-attribution schema.
 *   3. (Optional) Run `createFeedbackForms` once. It builds the Spanish
 *      feedback form and logs its ID + responder URL. Copy the ID into
 *      CONFIG.FEEDBACK_FORMS below, then save again.
 *   4. Run `installTriggers` once. Authorize all scopes on prompt. It installs
 *      one onFormSubmit trigger per form in BOTH CONFIG.FORMS and
 *      CONFIG.FEEDBACK_FORMS. Idempotent — safe to re-run.
 *   5. (Optional) Run `listTriggers` to confirm all triggers are live.
 *   6. Submit a test response to each form; confirm email + sheet row.
 *
 * The "From form" event source only appears in container-bound scripts. For
 * standalone scripts the triggers must be created programmatically, which is
 * what `installTriggers` does.
 *
 * Source of truth: references/phase0-intake-apps-script.gs in the aiac-club
 * plugin. If you edit in the Apps Script UI, keep your own copy in sync.
 */

const CONFIG = {
  // Your own Intake spreadsheet (the ID in its URL). Same value as the
  // aiac-club config key intake.sheet_id.
  SHEET_ID: 'REPLACE_WITH_YOUR_INTAKE_SHEET_ID',
  INTAKE_SHEET: 'Intake',
  FEEDBACK_SHEET: 'Feedback',
  // Where every intake and feedback notification goes (you, the facilitator).
  NOTIFICATION_EMAIL: 'REPLACE_WITH_YOUR_NOTIFICATION_ADDRESS',
  // Optional trainer attribution. Display name -> routing address.
  // Keys MUST match the trainer dropdown option strings EXACTLY; a mismatch
  // degrades to facilitator-only routing (see routeIntakeRecipients). Leave it
  // empty if you run every session yourself. The "direct" option of the
  // dropdown stays deliberately absent from this map.
  TRAINERS: {
    // 'Nombre tal como aparece en el formulario': 'su dirección de correo',
  },
  // Intake forms (Stage 1 of the Phase 0 funnel): form ID -> language.
  FORMS: {
    'REPLACE_WITH_ES_INTAKE_FORM_ID': 'ES'
  },
  // Optional post-session feedback forms: form ID -> language. Empty = no
  // feedback pipeline.
  FEEDBACK_FORMS: {}
};

// Canonical source for the trainer dropdown migration. Titles and choices are
// join keys shared with mapES and phase0-intake-config.md; keep exact.
const TRAINER_FORM_SCHEMA = {
  ES: {
    formId: 'REPLACE_WITH_ES_INTAKE_FORM_ID',
    itemIndex: 2,
    title: '¿Quién dirige tu sesión de onboarding?',
    helpText: 'Tus respuestas se comparten con la persona que dirige tu sesión y con el facilitador del programa.',
    // One option per person who runs sessions, plus your own "direct" option.
    options: ['REPLACE_WITH_TRAINER_NAME', 'Facilitador del programa (directo)']
  }
};

/**
 * Refuse to run with placeholder values: a script that installs triggers on a
 * form ID that does not exist, or mails a placeholder address, fails later and
 * silently. Fail loud, now.
 */
function assertConfigured_() {
  const values = [CONFIG.SHEET_ID, CONFIG.NOTIFICATION_EMAIL]
    .concat(Object.keys(CONFIG.FORMS))
    .concat(Object.keys(CONFIG.FEEDBACK_FORMS));
  Object.keys(TRAINER_FORM_SCHEMA).forEach(function (lang) {
    values.push(TRAINER_FORM_SCHEMA[lang].formId);
    values.push.apply(values, TRAINER_FORM_SCHEMA[lang].options);
  });
  const pending = values.filter(function (v) { return String(v).indexOf('REPLACE_WITH_') === 0; });
  if (pending.length) {
    throw new Error('Fill the REPLACE_WITH_ values in CONFIG / TRAINER_FORM_SCHEMA first: ' + pending.join(', '));
  }
}

/**
 * Idempotent trigger installer — run once from the Apps Script editor after
 * pasting this file. Removes any existing onFormSubmit triggers owned by this
 * project, then creates one trigger per form in CONFIG.FORMS AND
 * CONFIG.FEEDBACK_FORMS.
 */
function installTriggers() {
  assertConfigured_();
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'onFormSubmit') {
      ScriptApp.deleteTrigger(t);
    }
  });

  var created = [];
  var allForms = {};
  Object.keys(CONFIG.FORMS).forEach(function (id) { allForms[id] = 'intake:' + CONFIG.FORMS[id]; });
  Object.keys(CONFIG.FEEDBACK_FORMS).forEach(function (id) { allForms[id] = 'feedback:' + CONFIG.FEEDBACK_FORMS[id]; });

  Object.keys(allForms).forEach(function (formId) {
    var form = FormApp.openById(formId);
    ScriptApp.newTrigger('onFormSubmit')
      .forForm(form)
      .onFormSubmit()
      .create();
    created.push(allForms[formId] + ' (' + formId + ')');
  });

  Logger.log('Installed onFormSubmit triggers for: ' + (created.length ? created.join(', ') : '(none — check CONFIG)'));
}

/**
 * Diagnostic: list all currently-installed triggers for this project.
 */
function listTriggers() {
  var lines = ScriptApp.getProjectTriggers().map(function (t) {
    return [
      t.getUniqueId(),
      t.getHandlerFunction(),
      t.getEventType(),
      t.getTriggerSource(),
      t.getTriggerSourceId()
    ].join(' | ');
  });
  Logger.log(lines.length ? lines.join('\n') : '(no triggers installed)');
}

/**
 * Idempotent schema migration for trainer attribution.
 *
 * Converges every intake form in TRAINER_FORM_SCHEMA to a required dropdown at item index 2,
 * then ensures Intake!U1 and Feedback!M1 are labeled Trainer. Run manually from
 * the Apps Script editor after deploying this source; never run from a submit
 * trigger. Re-running produces the same form and sheet schema.
 */
function migrateTrainerAttribution() {
  assertConfigured_();
  Object.keys(TRAINER_FORM_SCHEMA).forEach(function (lang) {
    convergeTrainerQuestion_(lang, TRAINER_FORM_SCHEMA[lang]);
  });

  const ss = SpreadsheetApp.openById(CONFIG.SHEET_ID);
  const intake = ss.getSheetByName(CONFIG.INTAKE_SHEET);
  if (!intake) {
    throw new Error('migrateTrainerAttribution: missing required Intake sheet; refusing to guess a replacement');
  }
  const feedback = getOrCreateFeedbackSheet();
  convergeSheetHeader_(intake, 36, 21, 'Trainer');
  convergeSheetHeader_(feedback, 26, 13, 'Trainer');
  SpreadsheetApp.flush();

  Logger.log('migrateTrainerAttribution: converged trainer dropdown(s), Intake!U1, and Feedback!M1');
}

function convergeTrainerQuestion_(lang, schema) {
  const form = FormApp.openById(schema.formId);
  const items = form.getItems();
  const matchIndex = trainerQuestionMatchIndex_(items.map(function (item) {
    return { title: item.getTitle(), type: item.getType() };
  }), schema.title, FormApp.ItemType.LIST);

  var listItem;
  if (matchIndex >= 0) {
    listItem = items[matchIndex].asListItem();
  } else {
    listItem = form.addListItem().setTitle(schema.title);
  }

  if (listItem.getIndex() !== schema.itemIndex) {
    const genericItem = form.getItems()[listItem.getIndex()];
    form.moveItem(genericItem, schema.itemIndex);
  }
  listItem
    .setTitle(schema.title)
    .setHelpText(schema.helpText)
    .setChoiceValues(schema.options)
    .setRequired(true);

  const actual = form.getItems()[schema.itemIndex];
  const actualOptions = actual.asListItem().getChoices().map(function (choice) {
    return choice.getValue();
  });
  if (actual.getType() !== FormApp.ItemType.LIST ||
      actual.getTitle() !== schema.title ||
      actual.getHelpText() !== schema.helpText ||
      !actual.asListItem().isRequired() ||
      actualOptions.join('\n') !== schema.options.join('\n')) {
    throw new Error('migrateTrainerAttribution: ' + lang + ' verification failed after update');
  }
  Logger.log('migrateTrainerAttribution: ' + lang + ' form converged at item index ' + schema.itemIndex);
}

function trainerQuestionMatchIndex_(items, title, listType) {
  const matches = [];
  items.forEach(function (item, index) {
    if (item.title === title) matches.push({ index: index, type: item.type });
  });
  if (matches.length > 1) {
    throw new Error('migrateTrainerAttribution: duplicate trainer questions; refusing to guess');
  }
  if (matches.length === 1 && matches[0].type !== listType) {
    throw new Error('migrateTrainerAttribution: trainer question exists with non-DROP_DOWN type');
  }
  return matches.length === 1 ? matches[0].index : -1;
}

function columnsToInsert_(currentColumns, canonicalGridColumns) {
  return Math.max(0, canonicalGridColumns - currentColumns);
}

function convergeSheetHeader_(sheet, canonicalGridColumns, headerColumn, header) {
  const missing = columnsToInsert_(sheet.getMaxColumns(), canonicalGridColumns);
  if (missing > 0) {
    sheet.insertColumnsAfter(sheet.getMaxColumns(), missing);
  }
  sheet.getRange(1, headerColumn).setValue(header);
  if (sheet.getRange(1, headerColumn).getValue() !== header) {
    throw new Error('migrateTrainerAttribution: failed to set ' + sheet.getName() + ' header column ' + headerColumn);
  }
}

/**
 * Dispatcher — routes a submission to the intake or feedback handler based on
 * which CONFIG map the form ID belongs to.
 */
function onFormSubmit(e) {
  const formId = e.source.getId();
  if (CONFIG.FORMS[formId]) {
    handleIntake(e, CONFIG.FORMS[formId]);
  } else if (CONFIG.FEEDBACK_FORMS[formId]) {
    handleFeedback(e, CONFIG.FEEDBACK_FORMS[formId]);
  } else {
    Logger.log('onFormSubmit: unknown form ID ' + formId + ' — no handler.');
  }
}

/* ============================ INTAKE PIPELINE ============================ */

// Keep respondent text literal instead of letting Sheets interpret a formula.
function asLiteral(v) {
  return typeof v === 'string' && /^[=+\-@\t\r]/.test(v) ? "'" + v : v;
}

function handleIntake(e, lang) {
  const response = e.response;
  const formId = e.source.getId();

  const answers = {};
  response.getItemResponses().forEach(function (ir) {
    answers[ir.getItem().getTitle()] = ir.getResponse();
  });

  const c = lang === 'ES' ? mapES(answers) : mapEN(answers);

  const q1 = parseInt(c.fluencyUsage, 10) || 0;
  const q2 = parseInt(c.fluencyCLI, 10) || 0;
  const q3 = parseInt(c.fluencyTerminal, 10) || 0;
  const avg = (q1 + q2 + q3) / 3;
  const fluencyLevel = avg < 2 ? 1 : avg < 4 ? 2 : 3;

  SpreadsheetApp.openById(CONFIG.SHEET_ID)
    .getSheetByName(CONFIG.INTAKE_SHEET)
    .appendRow([
      response.getTimestamp(),
      asLiteral(c.email),
      asLiteral(c.name),
      asLiteral(c.os),
      asLiteral(c.country),
      asLiteral(c.timezone),
      asLiteral(c.claudeTier),
      asLiteral(c.role),
      asLiteral(c.company),
      q1, q2, q3, fluencyLevel,
      asLiteral(c.project1),
      asLiteral(c.project2),
      asLiteral(c.project3),
      asLiteral(c.pain),
      asLiteral(c.notes || ''),
      // Downstream skills (aiac-track-create, aiac-prep) read Language as EN|ES.
      lang,
      formId,
      asLiteral(c.trainer || '')
    ]);

  const subject = 'AI Acceleration Club intake — ' + c.name;
  const body = [
    'New intake form submission (' + lang + '):',
    '',
    'Name: ' + c.name,
    'Email: ' + c.email,
    'Role: ' + c.role + ' at ' + c.company,
    'Country: ' + c.country + ' (' + c.timezone + ')',
    'OS: ' + c.os,
    'Claude tier: ' + c.claudeTier,
    '',
    'Fluency level (computed): ' + fluencyLevel + '/3',
    '  Q1 (AI usage frequency):  ' + q1 + '/5',
    '  Q2 (CLI tool experience): ' + q2 + '/5',
    '  Q3 (Terminal comfort):    ' + q3 + '/5',
    '',
    'Project proposals:',
    '  1. ' + c.project1,
    '  2. ' + c.project2,
    '  3. ' + c.project3,
    '',
    'Primary workflow pain:',
    '  ' + c.pain,
    '',
    'Onboarded by: ' + (c.trainer || '(not answered)'),
    '',
    'Notes:',
    '  ' + (c.notes || '(none)'),
    '',
    '--',
    'Next action: send the prerequisites email, then /aiac-club:aiac-track-create "' + c.name + '"',
    'Tracking sheet: https://docs.google.com/spreadsheets/d/' + CONFIG.SHEET_ID + '/edit',
    'Form: ' + formId + ' (' + lang + ')'
  ].join('\n');

  MailApp.sendEmail(routeIntakeRecipients(c.trainer), subject, body);
}

/**
 * Attribution routing.
 *
 * The facilitator (CONFIG.NOTIFICATION_EMAIL) is ALWAYS a recipient — the
 * trainer is added, never substituted. An unknown, blank, or "direct" trainer
 * degrades to facilitator-only and logs. Attribution is best-effort, not
 * authentication: we never guess a trainer, because a wrong guess sends one
 * person's intake data to someone else.
 *
 * Returns a comma-separated recipient string for MailApp.sendEmail.
 */
function routeIntakeRecipients(trainer) {
  const facilitator = CONFIG.NOTIFICATION_EMAIL;
  const name = (trainer || '').trim();
  if (!name) {
    Logger.log('routeIntakeRecipients: no trainer on submission -> facilitator only');
    return facilitator;
  }
  // hasOwnProperty, not a bare lookup: a bare CONFIG.TRAINERS[name] inherits
  // Object.prototype, so a trainer value of 'constructor'/'toString' would
  // return a truthy function, skip the degrade branch below, and throw in
  // sendEmail AFTER the row was appended — data kept, notification silently
  // lost. Unreachable while the field is a strict dropdown; live the moment
  // anyone adds a free-text "Other..." option.
  const addr = Object.prototype.hasOwnProperty.call(CONFIG.TRAINERS, name)
    ? CONFIG.TRAINERS[name]
    : '';
  if (!addr) {
    Logger.log('routeIntakeRecipients: no routing email for trainer "' + name + '" -> facilitator only');
    return facilitator;
  }
  if (addr === facilitator) return facilitator;
  return facilitator + ',' + addr;
}

/**
 * Derive a trainee's trainer from the Intake tab: match column B (email),
 * return column U (Trainer). Powers feedback routing without collecting the
 * trainer a second time on the feedback form.
 *
 * Returns '' when the email is unknown (e.g. feedback submitted from a
 * different address than intake) — the caller must fall back to the facilitator, never
 * guess.
 */
function lookupTrainerByEmail(email) {
  const key = (email || '').trim().toLowerCase();
  if (!key) return '';
  const sheet = SpreadsheetApp.openById(CONFIG.SHEET_ID).getSheetByName(CONFIG.INTAKE_SHEET);
  if (!sheet) return '';
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return '';
  // Column U (21) may not exist yet: the sheet-schema change is a separate,
  // independently-deployable step. Reading past the grid THROWS, which would
  // take handleFeedback down with it — so degrade to "no attribution" instead.
  if (sheet.getMaxColumns() < 21) {
    Logger.log('lookupTrainerByEmail: Intake has no column U yet -> no attribution');
    return '';
  }
  // Columns B..U for every data row; scan newest-first so a repeat attendee
  // routes to their most recent trainer.
  const values = sheet.getRange(2, 2, lastRow - 1, 20).getValues();
  for (var i = values.length - 1; i >= 0; i--) {
    const rowEmail = String(values[i][0] || '').trim().toLowerCase();
    if (rowEmail && rowEmail === key) {
      return String(values[i][19] || '').trim(); // B is index 0 -> U is index 19
    }
  }
  return '';
}

function mapEN(a) {
  return {
    name: a['Full name'],
    email: a['Email address'],
    os: a['Operating system'],
    country: a['Country'],
    timezone: a['Timezone'],
    claudeTier: a['Claude subscription tier'],
    role: a['Your role'],
    company: a['Your company or firm'],
    fluencyUsage: a['How often do you currently use ChatGPT, Claude, or similar?'],
    fluencyCLI: a['Have you used Claude Code or another CLI-based AI tool?'],
    fluencyTerminal: a['Comfort level opening a terminal and running commands?'],
    project1: a['Project proposal #1'],
    project2: a['Project proposal #2'],
    project3: a['Project proposal #3'],
    pain: a['Primary workflow pain'],
    notes: a['Anything else your facilitator should know?'],
    trainer: a['Who is running your onboarding session?']
  };
}

function mapES(a) {
  return {
    name: a['Nombre completo'],
    email: a['Correo electrónico'],
    os: a['Sistema operativo'],
    country: a['País'],
    timezone: a['Zona horaria'],
    claudeTier: a['Plan de Claude'],
    role: a['Tu rol'],
    company: a['Tu empresa o firma'],
    fluencyUsage: a['¿Con qué frecuencia usas ChatGPT, Claude u otra IA similar?'],
    fluencyCLI: a['¿Has usado Claude Code u otra herramienta de IA basada en terminal (CLI)?'],
    fluencyTerminal: a['¿Qué tan cómodo te sientes abriendo una terminal y escribiendo comandos?'],
    project1: a['Propuesta de proyecto #1'],
    project2: a['Propuesta de proyecto #2'],
    project3: a['Propuesta de proyecto #3'],
    pain: a['Dolor principal del flujo de trabajo'],
    notes: a['¿Algo más que tu facilitador debería saber?'],
    trainer: a['¿Quién dirige tu sesión de onboarding?']
  };
}

/* =========================== FEEDBACK PIPELINE =========================== */

/**
 * Question titles are the join key between the form and map*_feedback().
 * Renaming a question in the Forms UI WILL break the handler until the maps
 * below are updated. createFeedbackForms() builds forms with exactly these
 * titles.
 */
const FEEDBACK_TITLES = {
  EN: {
    session: 'Which session are you reviewing?',
    nps: 'How likely are you to recommend the AI Acceleration Club to a peer? (0 = not at all, 10 = absolutely)',
    usefulness: 'How useful was this session for your real work? (1–5)',
    pace: 'Was the pace and clarity right? (1–5)',
    friction: 'What was confusing, slow, or frustrating?',
    valuable: 'What was the most valuable thing you took away?',
    nextAction: 'What will you actually do with this before the next session?',
    other: 'Anything else you would like to share or request?'
  },
  ES: {
    session: '¿Qué sesión estás evaluando?',
    nps: '¿Qué tan probable es que recomiendes el Club de Aceleración IA a un colega? (0 = para nada, 10 = totalmente)',
    usefulness: '¿Qué tan útil fue esta sesión para tu trabajo real? (1–5)',
    pace: '¿El ritmo y la claridad fueron los adecuados? (1–5)',
    friction: '¿Qué te resultó confuso, lento o frustrante?',
    valuable: '¿Qué fue lo más valioso que te llevaste?',
    nextAction: '¿Qué vas a hacer concretamente con esto antes de la próxima sesión?',
    other: '¿Algo más que quieras compartir o pedir?'
  }
};

const FEEDBACK_SESSION_OPTIONS = [
  'Phase 0 — onboarding session',
  'Phase 1 — project session',
  'Other'
];

function handleFeedback(e, lang) {
  const response = e.response;
  const formId = e.source.getId();
  const T = FEEDBACK_TITLES[lang] || FEEDBACK_TITLES.EN;

  const answers = {};
  response.getItemResponses().forEach(function (ir) {
    answers[ir.getItem().getTitle()] = ir.getResponse();
  });

  // setCollectEmail(true) captures the respondent email outside the item list.
  var email = '';
  try { email = response.getRespondentEmail() || ''; } catch (err) { email = ''; }

  const nps = parseInt(answers[T.nps], 10);
  const usefulness = parseInt(answers[T.usefulness], 10);
  const pace = parseInt(answers[T.pace], 10);

  // Attribution is DERIVED, not collected: join to Intake on email. A trainee
  // who submits feedback from a different address than intake yields no match
  // -> '' and a log line. Never guess. The lookup touches a second sheet, so it
  // must never be able to cost us the row or the notification.
  var fbTrainer = '';
  try {
    fbTrainer = lookupTrainerByEmail(email);
  } catch (err) {
    Logger.log('handleFeedback: trainer lookup failed (' + err + ') -> unattributed');
  }

  getOrCreateFeedbackSheet().appendRow([
    response.getTimestamp(),
    asLiteral(email),
    asLiteral(answers[T.session] || ''),
    isNaN(nps) ? '' : nps,
    isNaN(usefulness) ? '' : usefulness,
    isNaN(pace) ? '' : pace,
    asLiteral(answers[T.friction] || ''),
    asLiteral(answers[T.valuable] || ''),
    asLiteral(answers[T.nextAction] || ''),
    asLiteral(answers[T.other] || ''),
    lang,
    formId,
    asLiteral(fbTrainer)
  ]);

  const subject = 'AIAC feedback — ' + (email || 'anónimo') + ' — ' + (answers[T.session] || '?');
  const body = [
    'New post-session feedback (' + lang + '):',
    '',
    'From: ' + (email || '(email not collected)'),
    'Session: ' + (answers[T.session] || '?'),
    '',
    'NPS (recommend 0-10): ' + (isNaN(nps) ? '—' : nps),
    'Usefulness (1-5):     ' + (isNaN(usefulness) ? '—' : usefulness),
    'Pace/clarity (1-5):   ' + (isNaN(pace) ? '—' : pace),
    '',
    'Friction:',
    '  ' + (answers[T.friction] || '(none)'),
    '',
    'Most valuable:',
    '  ' + (answers[T.valuable] || '(none)'),
    '',
    'Next action:',
    '  ' + (answers[T.nextAction] || '(none)'),
    '',
    'Other / requests:',
    '  ' + (answers[T.other] || '(none)'),
    '',
    '--',
    'Feedback sheet: https://docs.google.com/spreadsheets/d/' + CONFIG.SHEET_ID + '/edit',
    'Form: ' + formId + ' (' + lang + ')'
  ].join('\n');

  // Feedback goes to the FACILITATOR ONLY, never to the trainer being
  // evaluated: the form asks for blunt criticism and discloses no wider
  // audience. Attribution is not lost — the trainer is derived and persisted
  // to the Feedback sheet (column M) above. To route it to the trainer too,
  // first add a disclosure line to the feedback form(s), then change the
  // recipient below to routeIntakeRecipients(fbTrainer).
  MailApp.sendEmail(CONFIG.NOTIFICATION_EMAIL, subject, body);
}

/**
 * Ensure the Feedback sheet tab exists with the canonical header row.
 */
function getOrCreateFeedbackSheet() {
  const ss = SpreadsheetApp.openById(CONFIG.SHEET_ID);
  var sheet = ss.getSheetByName(CONFIG.FEEDBACK_SHEET);
  if (!sheet) {
    sheet = ss.insertSheet(CONFIG.FEEDBACK_SHEET);
    sheet.appendRow([
      'Timestamp', 'Email', 'Session', 'NPS', 'Usefulness', 'Pace',
      'Friction', 'MostValuable', 'NextAction', 'Other', 'Language', 'FormID',
      'Trainer'
    ]);
    sheet.setFrozenRows(1);
  }
  return sheet;
}

/**
 * One-time builder for the EN + ES post-session feedback forms.
 * Run from the editor, then copy the logged IDs into CONFIG.FEEDBACK_FORMS.
 * Idempotent-ish: re-running creates NEW forms (Apps Script has no "find form
 * by title"); only run once, or delete the prior forms first.
 */
function createFeedbackForms() {
  var out = [];
  ['ES'].forEach(function (lang) {
    var T = FEEDBACK_TITLES[lang];
    var isES = lang === 'ES';
    var title = isES
      ? 'Club de Aceleración IA — Feedback de Sesión'
      : 'AI Acceleration Club — Session Feedback';
    var intro = isES
      ? 'Dos minutos para ayudarnos a mejorar el Club. Sé directo y sin filtro — el feedback crudo es el más útil. Solo las dos primeras preguntas son obligatorias.'
      : 'Two minutes to help us improve the Club. Be blunt and unfiltered — raw feedback is the most useful. Only the first two questions are required.';

    var form = FormApp.create(title);
    form.setDescription(intro);
    form.setCollectEmail(true);

    // Session (required, dropdown)
    form.addListItem().setTitle(T.session).setChoiceValues(FEEDBACK_SESSION_OPTIONS).setRequired(true);
    // NPS 0-10 (required)
    form.addScaleItem().setTitle(T.nps).setBounds(0, 10).setRequired(true);
    // Usefulness 1-5 (required)
    form.addScaleItem().setTitle(T.usefulness).setBounds(1, 5).setRequired(true);
    // Pace 1-5 (optional)
    form.addScaleItem().setTitle(T.pace).setBounds(1, 5).setRequired(false);
    // Open-text (all optional)
    form.addParagraphTextItem().setTitle(T.friction).setRequired(false);
    form.addParagraphTextItem().setTitle(T.valuable).setRequired(false);
    form.addParagraphTextItem().setTitle(T.nextAction).setRequired(false);
    form.addParagraphTextItem().setTitle(T.other).setRequired(false);

    out.push(lang + ' feedback form:'
      + '\n  id: ' + form.getId()
      + '\n  edit: ' + form.getEditUrl()
      + '\n  responder: ' + form.getPublishedUrl());
  });
  Logger.log('Created feedback forms — copy the IDs into CONFIG.FEEDBACK_FORMS, then run installTriggers:\n\n' + out.join('\n\n'));
}

/**
 * Build the Spanish intake form with the exact titles mapES() reads. Run once
 * from the editor if you do not have an intake form yet; then put the logged
 * ID in CONFIG.FORMS and TRAINER_FORM_SCHEMA.ES.formId and run
 * migrateTrainerAttribution (which adds the trainer dropdown at index 2).
 * Does not need CONFIG to be filled.
 */
function createIntakeFormES() {
  var form = FormApp.create('Club de Aceleración IA — Preparación Sesión 0');
  form.setDescription('Unos minutos para preparar tu sesión. Tus respuestas las ve sólo quien dirige tu sesión.');
  form.addTextItem().setTitle('Nombre completo').setRequired(true);
  form.addTextItem().setTitle('Correo electrónico').setRequired(true);
  form.addMultipleChoiceItem().setTitle('Sistema operativo').setChoiceValues(['Mac', 'Windows', 'Linux']).setRequired(true);
  form.addTextItem().setTitle('País').setRequired(true);
  form.addTextItem().setTitle('Zona horaria').setRequired(true);
  form.addMultipleChoiceItem().setTitle('Plan de Claude').setChoiceValues(['Pro ($20/mes)', 'Max 5x ($100/mes)']).setRequired(true);
  form.addTextItem().setTitle('Tu rol').setRequired(true);
  form.addTextItem().setTitle('Tu empresa o firma').setRequired(false);
  form.addScaleItem().setTitle('¿Con qué frecuencia usas ChatGPT, Claude u otra IA similar?').setBounds(1, 5).setRequired(true);
  form.addScaleItem().setTitle('¿Has usado Claude Code u otra herramienta de IA basada en terminal (CLI)?').setBounds(1, 5).setRequired(true);
  form.addScaleItem().setTitle('¿Qué tan cómodo te sientes abriendo una terminal y escribiendo comandos?').setBounds(1, 5).setRequired(true);
  form.addParagraphTextItem().setTitle('Propuesta de proyecto #1').setRequired(true);
  form.addParagraphTextItem().setTitle('Propuesta de proyecto #2').setRequired(false);
  form.addParagraphTextItem().setTitle('Propuesta de proyecto #3').setRequired(false);
  form.addParagraphTextItem().setTitle('Dolor principal del flujo de trabajo').setRequired(true);
  form.addParagraphTextItem().setTitle('¿Algo más que tu facilitador debería saber?').setRequired(false);
  Logger.log('Created intake form:\n  id: ' + form.getId()
    + '\n  edit: ' + form.getEditUrl()
    + '\n  responder: ' + form.getPublishedUrl()
    + '\nPut the id in CONFIG.FORMS and TRAINER_FORM_SCHEMA.ES.formId, then run migrateTrainerAttribution.');
}
