(function () {
  window.Lemmanaid = window.Lemmanaid || {};

  function getInitialData() {
    var el = document.getElementById('page-data');
    if (!el) {
      return { data: [] };
    }

    try {
      return JSON.parse(el.textContent || '{}');
    } catch (err) {
      console.error('Failed to parse page bootstrap data', err);
      return { data: [] };
    }
  }

  $(function () {
    var tableUI = window.Lemmanaid.tableUI;
    var modeUI = window.Lemmanaid.modeUI;
    var step1 = window.Lemmanaid.step1Feature;
    var step2 = window.Lemmanaid.step2Feature;
    var step3 = window.Lemmanaid.step3Feature;

    var bootstrapData = getInitialData();
    tableUI.init(bootstrapData.data || []);

    $('#symbols-form').on('submit', function (e) {
      e.preventDefault();
      step1.submit();
    });

    $('#symbol-search').on('input', function () {
      tableUI.renderTable();
    });

    $('#llm-button').on('click', function () {
      step2.submit();
    });

    $('#roughspec-button').on('click', function () {
      step3.submit();
    });

    $('#tab-pure-neural').on('click', function () {
      modeUI.setMode('pure');
    });

    $('#tab-neuro-symbolic').on('click', function () {
      modeUI.setMode('neuro');
    });

    modeUI.setMode('pure');
  });
})();
