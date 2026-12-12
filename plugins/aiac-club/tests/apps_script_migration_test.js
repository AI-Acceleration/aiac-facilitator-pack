const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const sourcePath = process.argv[2];
if (!sourcePath) throw new Error('usage: node apps_script_migration_test.js <apps-script-source>');

const context = {
  FormApp: { ItemType: { LIST: 'LIST' } },
  Logger: { log: function () {} },
  console
};
vm.createContext(context);
vm.runInContext(fs.readFileSync(sourcePath, 'utf8'), context, { filename: sourcePath });
assert.equal(
  vm.runInContext('TRAINER_FORM_SCHEMA.ES.helpText', context),
  'Tus respuestas se comparten con la persona que dirige tu sesión y con el facilitador del programa.',
  'Spanish migration carries the consent disclosure'
);
assert.equal(vm.runInContext('Object.keys(TRAINER_FORM_SCHEMA).join()', context), 'ES', 'only the Spanish form ships');
assert.throws(
  function () { vm.runInContext('assertConfigured_()', context); },
  /REPLACE_WITH_/,
  'placeholder CONFIG refuses to install triggers or migrate'
);

function makeForm() {
  const state = { items: [] };

  function addGeneric(title, type) {
    const values = { title, type, helpText: '', choices: [], required: false };
    const generic = {
      __genericItem: true,
      getIndex: function () { return state.items.indexOf(generic); },
      getTitle: function () { return values.title; },
      getType: function () { return values.type; },
      getHelpText: function () { return values.helpText; },
      asListItem: function () { return listItem; }
    };
    const listItem = {
      getIndex: generic.getIndex,
      setTitle: function (value) { values.title = value; return listItem; },
      setHelpText: function (value) { values.helpText = value; return listItem; },
      setChoiceValues: function (value) { values.choices = value.slice(); return listItem; },
      setRequired: function (value) { values.required = value; return listItem; },
      isRequired: function () { return values.required; },
      getChoices: function () {
        return values.choices.map(function (value) {
          return { getValue: function () { return value; } };
        });
      }
    };
    state.items.push(generic);
    return { generic, listItem };
  }

  addGeneric('First question', 'TEXT');
  addGeneric('Second question', 'TEXT');

  return {
    getItems: function () { return state.items.slice(); },
    addListItem: function () { return addGeneric('', 'LIST').listItem; },
    moveItem: function (item, index) {
      assert.equal(item.__genericItem, true, 'Form.moveItem must receive a generic Item');
      const oldIndex = state.items.indexOf(item);
      state.items.splice(oldIndex, 1);
      state.items.splice(index, 0, item);
    }
  };
}

const schema = {
  formId: 'fixture-form',
  itemIndex: 2,
  title: 'Who is running your onboarding session?',
  helpText: 'Consent text',
  options: ['Trainer Uno', 'Facilitador del programa (directo)']
};
const createForm = makeForm();
context.FormApp.openById = function () { return createForm; };
context.convergeTrainerQuestion_('EN', schema);
assert.equal(createForm.getItems()[2].getTitle(), schema.title, 'create path converges the new dropdown');

assert.equal(
  context.trainerQuestionMatchIndex_([], schema.title, 'LIST'),
  -1,
  'no matching item selects the create branch'
);
assert.equal(
  context.trainerQuestionMatchIndex_([
    { title: 'Other', type: 'TEXT' },
    { title: schema.title, type: 'LIST' }
  ], schema.title, 'LIST'),
  1,
  'one list match selects the existing item'
);
assert.throws(
  function () {
    context.trainerQuestionMatchIndex_([
      { title: schema.title, type: 'LIST' },
      { title: schema.title, type: 'LIST' }
    ], schema.title, 'LIST');
  },
  /duplicate/,
  'duplicate titles fail closed'
);
assert.throws(
  function () {
    context.trainerQuestionMatchIndex_([
      { title: schema.title, type: 'TEXT' }
    ], schema.title, 'LIST');
  },
  /non-DROP_DOWN/,
  'a matching item with the wrong type fails closed'
);
assert.equal(context.columnsToInsert_(20, 36), 16, 'short sheets expand to the canonical width');
assert.equal(context.columnsToInsert_(40, 36), 0, 'wide sheets are never shrunk');

assert.equal(context.asLiteral('=HYPERLINK(1)'), "'=HYPERLINK(1)");
assert.equal(context.asLiteral('hola'), 'hola');
assert.equal(context.asLiteral(5), 5);
for (const prefix of ['=', '+', '-', '@', '\t', '\r']) {
  assert.equal(context.asLiteral(prefix + 'texto'), "'" + prefix + 'texto');
}
const timestamp = new Date('2026-01-01T00:00:00Z');
for (const value of ['', ' =texto', "'texto", 0, -5, timestamp, null, undefined]) {
  assert.equal(context.asLiteral(value), value, 'ordinary values keep their value and type');
}

const payload = '=HYPERLINK(1)';
const rows = { Intake: [], Feedback: [] };
const sheets = {};
for (const name of Object.keys(rows)) {
  sheets[name] = {
    appendRow: function (row) { rows[name].push(row); },
    getLastRow: function () { return 2; },
    getMaxColumns: function () { return 21; },
    getRange: function () {
      return { getValues: function () { return [[payload].concat(Array(18).fill(''), [payload])]; } };
    }
  };
}
context.SpreadsheetApp = {
  openById: function () { return { getSheetByName: function (name) { return sheets[name]; } }; }
};
context.MailApp = { sendEmail: function () {} };

function submission(answers) {
  return {
    source: { getId: function () { return 'fixture-form'; } },
    response: {
      getTimestamp: function () { return timestamp; },
      getRespondentEmail: function () { return payload; },
      getItemResponses: function () {
        return Object.entries(answers).map(function ([title, value]) {
          return {
            getItem: function () { return { getTitle: function () { return title; } }; },
            getResponse: function () { return value; }
          };
        });
      }
    }
  };
}

const intakeAnswers = {};
for (const title of [
  'Full name', 'Email address', 'Operating system', 'Country', 'Timezone',
  'Claude subscription tier', 'Your role', 'Your company or firm',
  'Project proposal #1', 'Project proposal #2', 'Project proposal #3',
  'Primary workflow pain', 'Anything else your facilitator should know?',
  'Who is running your onboarding session?'
]) intakeAnswers[title] = payload;
intakeAnswers['How often do you currently use ChatGPT, Claude, or similar?'] = '1';
intakeAnswers['Have you used Claude Code or another CLI-based AI tool?'] = '3';
intakeAnswers['Comfort level opening a terminal and running commands?'] = '5';
context.handleIntake(submission(intakeAnswers), 'EN');
const intakeRow = rows.Intake[0];
assert.equal(intakeRow.length, 21);
assert.equal(intakeRow[0], timestamp, 'intake timestamp stays a Date');
for (const index of [1, 2, 3, 4, 5, 6, 7, 8, 13, 14, 15, 16, 17, 20]) {
  assert.equal(intakeRow[index], "'" + payload, 'intake respondent column ' + index + ' is literal');
}
assert.deepEqual(Array.from(intakeRow.slice(9, 13)), [1, 3, 5, 2], 'fluency scores stay numeric');
assert.deepEqual(Array.from(intakeRow.slice(18, 20)), ['EN', 'fixture-form']);

const feedbackTitles = vm.runInContext('FEEDBACK_TITLES.EN', context);
const feedbackAnswers = {};
for (const key of ['session', 'friction', 'valuable', 'nextAction', 'other']) {
  feedbackAnswers[feedbackTitles[key]] = payload;
}
feedbackAnswers[feedbackTitles.nps] = '9';
feedbackAnswers[feedbackTitles.usefulness] = '5';
feedbackAnswers[feedbackTitles.pace] = '4';
context.handleFeedback(submission(feedbackAnswers), 'EN');
const feedbackRow = rows.Feedback[0];
assert.equal(feedbackRow.length, 13);
assert.equal(feedbackRow[0], timestamp, 'feedback timestamp stays a Date');
for (const index of [1, 2, 6, 7, 8, 9, 12]) {
  assert.equal(feedbackRow[index], "'" + payload, 'feedback respondent column ' + index + ' is literal');
}
assert.deepEqual(Array.from(feedbackRow.slice(3, 6)), [9, 5, 4], 'feedback ratings stay numeric');
assert.deepEqual(Array.from(feedbackRow.slice(10, 12)), ['EN', 'fixture-form']);

const esTitles = ['¿Con qué frecuencia usas ChatGPT, Claude u otra IA similar?',
  '¿Qué tan cómodo te sientes abriendo una terminal y escribiendo comandos?'];
const esAnswers = { 'Nombre completo': 'Ana', 'Correo electrónico': 'ana' };
esAnswers[esTitles[0]] = '2';
esAnswers[esTitles[1]] = '4';
const mapped = context.mapES(esAnswers);
assert.equal(mapped.fluencyUsage, '2', 'mapES reads the tuteo usage title');
assert.equal(mapped.fluencyTerminal, '4', 'mapES reads the tuteo terminal title');
