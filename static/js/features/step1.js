(function () {
  window.Lemmanaid = window.Lemmanaid || {};

  var api = window.Lemmanaid.apiClient;
  var tableUI = window.Lemmanaid.tableUI;
  var modeUI = window.Lemmanaid.modeUI;
  var pollTimer = null;

  function setButtonLoading(loading) {
    var button = $('#symbols-button');
    button.prop('disabled', loading);
    button.text(loading ? 'Working...' : 'Get Symbols');
  }

  function clearPollTimer() {
    if (pollTimer) {
      clearInterval(pollTimer);
      pollTimer = null;
    }
  }

  function pollJob(jobId) {
    clearPollTimer();
    pollTimer = setInterval(function () {
      api.getJob(jobId)
        .done(function (job) {
          if (job.status === 'completed') {
            clearPollTimer();
            setButtonLoading(false);
            tableUI.resetRows(job.data || []);
            modeUI.renderStep1Status('success', 'Symbol extraction completed.');
            modeUI.clearAllGeneration();
            modeUI.clearRoughspecPanel();
          } else if (job.status === 'failed') {
            clearPollTimer();
            setButtonLoading(false);
            modeUI.renderStep1Status('danger', 'Symbol extraction failed: ' + (job.error || 'unknown error'));
          } else {
            modeUI.renderStep1Status('info', 'Symbol extraction is ' + job.status + '...');
          }
        })
        .fail(function () {
          clearPollTimer();
          setButtonLoading(false);
          modeUI.renderStep1Status('danger', 'Could not fetch job status.');
        });
    }, 1000);
  }

  function submit() {
    clearPollTimer();
    setButtonLoading(true);
    modeUI.renderStep1Status('info', 'Queueing symbol extraction...');

    api.requestSymbolExtraction($('#symbols-form').serialize())
      .done(function (response) {
        modeUI.renderStep1Status('info', 'Symbol extraction is queued...');
        pollJob(response.job_id);
      })
      .fail(function (xhr) {
        setButtonLoading(false);
        modeUI.renderStep1Status('danger', api.createApiError('Could not start symbol extraction.', xhr));
      });
  }

  window.Lemmanaid.step1Feature = {
    submit: submit,
  };
})();
