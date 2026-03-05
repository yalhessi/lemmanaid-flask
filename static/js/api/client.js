(function () {
  window.Lemmanaid = window.Lemmanaid || {};

  function createApiError(defaultMessage, xhr) {
    if (xhr && xhr.responseJSON && xhr.responseJSON.error) {
      return xhr.responseJSON.error;
    }
    return defaultMessage;
  }

  function requestSymbolExtraction(formData) {
    return $.ajax({
      url: '/get_symbols',
      method: 'POST',
      data: formData,
    });
  }

  function getJob(jobId) {
    return $.getJSON('/jobs/' + jobId);
  }

  function generateFromSymbols(mode, selectedSymbols) {
    var llmUrl = mode === 'pure'
      ? '/generate_pure_neural_candidate'
      : '/generate_templates_from_symbols';

    return $.ajax({
      url: llmUrl,
      method: 'POST',
      contentType: 'application/json',
      data: JSON.stringify({ selected_symbols: selectedSymbols }),
    });
  }

  function requestRoughspecCandidates(template, selectedSymbols) {
    return $.ajax({
      url: '/roughspec_candidates',
      method: 'POST',
      contentType: 'application/json',
      data: JSON.stringify({
        template: template,
        selected_symbols: selectedSymbols,
      }),
    });
  }

  window.Lemmanaid.apiClient = {
    createApiError: createApiError,
    requestSymbolExtraction: requestSymbolExtraction,
    getJob: getJob,
    generateFromSymbols: generateFromSymbols,
    requestRoughspecCandidates: requestRoughspecCandidates,
  };
})();
