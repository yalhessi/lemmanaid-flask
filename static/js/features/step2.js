(function () {
  window.Lemmanaid = window.Lemmanaid || {};

  var api = window.Lemmanaid.apiClient;
  var tableUI = window.Lemmanaid.tableUI;
  var modeUI = window.Lemmanaid.modeUI;

  function setButtonLoading(loading) {
    var mode = modeUI.getMode();
    var button = $('#llm-button');
    button.prop('disabled', loading);
    button.text(loading ? 'Generating...' : (mode === 'pure' ? 'Generate Candidate' : 'Generate Template'));
  }

  function submit() {
    var mode = modeUI.getMode();
    var selectedRows = tableUI.getSelectedRows();
    if (selectedRows.length === 0) {
      modeUI.setGenerationStatus('warning', 'Select at least one symbol first.');
      return;
    }

    var selectedPayload = selectedRows.map(function (row) {
      return { symbol: row.symbol, type: row.type };
    });

    setButtonLoading(true);
    modeUI.setGenerationStatus('info', mode === 'pure'
      ? 'Sending selected symbols to purely neural model...'
      : 'Sending selected symbols to finetuned model...');
    $('#llm-output').empty();

    api.generateFromSymbols(mode, selectedPayload)
      .done(function (response) {
        var completion = response.result && response.result.completion ? response.result.completion : '';
        modeUI.setGenerationStatus('success', mode === 'pure'
          ? 'Purely neural candidate generation completed.'
          : 'Template generation completed.');
        modeUI.setGenerationText(completion || 'Model returned empty output.');
        if (mode === 'neuro') {
          modeUI.clearRoughspecPanel();
        }
      })
      .fail(function (xhr) {
        modeUI.setGenerationStatus('danger', api.createApiError('LLM call failed.', xhr));
        modeUI.setGenerationText('');
        modeUI.renderModePanel(mode);
        if (mode === 'neuro') {
          modeUI.clearRoughspecPanel();
        }
      })
      .always(function () {
        setButtonLoading(false);
      });
  }

  window.Lemmanaid.step2Feature = {
    submit: submit,
  };
})();
