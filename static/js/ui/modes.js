(function () {
  window.Lemmanaid = window.Lemmanaid || {};

  var activeMode = 'pure';
  var generationState = {
    pure: { text: '', status: null },
    neuro: { text: '', status: null },
  };

  function renderAlert(containerSelector, level, message) {
    var alert = $('<div></div>')
      .addClass('alert alert-' + level)
      .attr('role', 'alert')
      .text(message);
    $(containerSelector).empty().append(alert);
  }

  function renderModePanel(mode) {
    $('#llm-status').empty();
    $('#llm-output').empty();

    var status = generationState[mode].status;
    if (status) {
      renderAlert('#llm-status', status.level, status.message);
    }

    if (generationState[mode].text) {
      var card = $('<div></div>').addClass('card bg-dark border-secondary');
      var cardBody = $('<div></div>').addClass('card-body text-start');
      var title = $('<h5></h5>').addClass('card-title').text('LLM Output');
      var body = $('<pre></pre>').addClass('mb-0 text-light').text(generationState[mode].text);
      cardBody.append(title).append(body);
      card.append(cardBody);
      $('#llm-output').append(card);
    }
  }

  function setMode(mode) {
    activeMode = mode;
    $('#tab-pure-neural').toggleClass('active', mode === 'pure');
    $('#tab-neuro-symbolic').toggleClass('active', mode === 'neuro');

    var isNeuro = mode === 'neuro';
    $('#step3-section').toggle(isNeuro);
    $('#llm-button').text(isNeuro ? 'Generate Template' : 'Generate Candidate');
    $('.step-title').eq(1).text(isNeuro ? 'Generate Template' : 'Generate Candidate');
    $('.step-help').eq(1).html(isNeuro
      ? 'Select symbols in the table, then click <strong>Generate Template</strong>.'
      : 'Select symbols in the table, then click <strong>Generate Candidate</strong>.');
    renderModePanel(mode);
  }

  function getMode() {
    return activeMode;
  }

  function setGenerationStatus(level, message) {
    generationState[activeMode].status = { level: level, message: message };
    renderAlert('#llm-status', level, message);
  }

  function setGenerationText(text) {
    generationState[activeMode].text = text;
    var card = $('<div></div>').addClass('card bg-dark border-secondary');
    var cardBody = $('<div></div>').addClass('card-body text-start');
    var title = $('<h5></h5>').addClass('card-title').text('LLM Output');
    var body = $('<pre></pre>').addClass('mb-0 text-light').text(text);
    cardBody.append(title).append(body);
    card.append(cardBody);
    $('#llm-output').empty().append(card);
  }

  function clearGeneration(mode) {
    generationState[mode].text = '';
    generationState[mode].status = null;
  }

  function clearAllGeneration() {
    clearGeneration('pure');
    clearGeneration('neuro');
    renderModePanel(activeMode);
  }

  function clearRoughspecPanel() {
    $('#roughspec-status').empty();
    $('#roughspec-output').empty();
  }

  function getNeuroTemplate() {
    return generationState.neuro.text;
  }

  function renderStep1Status(level, message) {
    renderAlert('#job-status', level, message);
  }

  function renderStep3Status(level, message) {
    renderAlert('#roughspec-status', level, message);
  }

  function renderStep3Output(candidates) {
    var card = $('<div></div>').addClass('card bg-dark border-secondary');
    var cardBody = $('<div></div>').addClass('card-body text-start');
    var title = $('<h5></h5>').addClass('card-title').text('RoughSpec Candidates');
    cardBody.append(title);

    if (!Array.isArray(candidates) || candidates.length === 0) {
      cardBody.append($('<p></p>').addClass('mb-0 text-light').text('No candidates generated.'));
      card.append(cardBody);
      $('#roughspec-output').empty().append(card);
      return;
    }

    var list = $('<ol></ol>').addClass('candidate-list text-light');
    candidates.forEach(function (candidate) {
      list.append($('<li></li>').addClass('candidate-item').text(candidate));
    });
    cardBody.append(list);
    card.append(cardBody);
    $('#roughspec-output').empty().append(card);
  }

  window.Lemmanaid.modeUI = {
    setMode: setMode,
    getMode: getMode,
    setGenerationStatus: setGenerationStatus,
    setGenerationText: setGenerationText,
    clearAllGeneration: clearAllGeneration,
    clearRoughspecPanel: clearRoughspecPanel,
    getNeuroTemplate: getNeuroTemplate,
    renderStep1Status: renderStep1Status,
    renderStep3Status: renderStep3Status,
    renderStep3Output: renderStep3Output,
    renderModePanel: renderModePanel,
  };
})();
