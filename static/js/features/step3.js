(function () {
  window.Lemmanaid = window.Lemmanaid || {};

  var api = window.Lemmanaid.apiClient;
  var tableUI = window.Lemmanaid.tableUI;
  var modeUI = window.Lemmanaid.modeUI;

  function setButtonLoading(loading) {
    var button = $('#roughspec-button');
    button.prop('disabled', loading);
    button.text(loading ? 'Generating...' : 'Generate RoughSpec Candidates');
  }

  function submit() {
    var neuroTemplate = modeUI.getNeuroTemplate();
    var selectedRows = tableUI.getSelectedRows();

    if (!neuroTemplate || !neuroTemplate.trim()) {
      modeUI.renderStep3Status('warning', 'Generate a template in Step 2 first.');
      return;
    }

    if (selectedRows.length === 0) {
      modeUI.renderStep3Status('warning', 'Select at least one symbol first.');
      return;
    }

    var selectedPayload = selectedRows.map(function (row) {
      return { symbol: row.symbol, type: row.type };
    });

    setButtonLoading(true);
    modeUI.renderStep3Status('info', 'Generating RoughSpec candidates...');
    $('#roughspec-output').empty();

    api.requestRoughspecCandidates(neuroTemplate, selectedPayload)
      .done(function (response) {
        var candidates = response.candidates || [];
        modeUI.renderStep3Status('success', 'Candidate generation completed (' + candidates.length + ').');
        modeUI.renderStep3Output(candidates);
      })
      .fail(function (xhr) {
        modeUI.renderStep3Status('danger', api.createApiError('RoughSpec call failed.', xhr));
        $('#roughspec-output').empty();
      })
      .always(function () {
        setButtonLoading(false);
      });
  }

  window.Lemmanaid.step3Feature = {
    submit: submit,
  };
})();
