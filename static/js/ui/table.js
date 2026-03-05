(function () {
  window.Lemmanaid = window.Lemmanaid || {};

  var checkboxStates = {};
  var allRows = [];
  var isRestoringSelection = false;

  function rowMatchesSearch(row, query) {
    if (!query) {
      return true;
    }
    var q = query.toLowerCase();
    return (
      String(row.symbol || '').toLowerCase().indexOf(q) !== -1 ||
      String(row.type || '').toLowerCase().indexOf(q) !== -1
    );
  }

  function renderTable() {
    var query = $('#symbol-search').val() || '';
    var selectedRows = [];
    var otherRows = [];

    allRows.forEach(function (row) {
      var isSelected = checkboxStates[row.symbol] === true;
      if (isSelected) {
        selectedRows.push(row);
        return;
      }

      if (rowMatchesSearch(row, query)) {
        otherRows.push(row);
      }
    });

    $('#table').bootstrapTable('load', selectedRows.concat(otherRows));
  }

  function getSelectedRows() {
    var tableData = $('#table').bootstrapTable('getData');
    return tableData.filter(function (row) {
      return checkboxStates[row.symbol] === true;
    });
  }

  function resetRows(rows) {
    checkboxStates = {};
    allRows = rows || [];
    renderTable();
  }

  function init(initialRows) {
    allRows = initialRows || [];
    $('#table').bootstrapTable({
      data: allRows,
    });
    bindEvents();
    renderTable();
  }

  function bindEvents() {
    $('#table').on('check.bs.table uncheck.bs.table', function (e, row) {
      if (isRestoringSelection) {
        return;
      }
      checkboxStates[row.symbol] = e.type === 'check';
      renderTable();
    });

    $('#table').on('check-all.bs.table', function (e, rows) {
      if (isRestoringSelection) {
        return;
      }
      rows.forEach(function (row) {
        checkboxStates[row.symbol] = true;
      });
      renderTable();
    });

    $('#table').on('uncheck-all.bs.table', function (e, rows) {
      if (isRestoringSelection) {
        return;
      }
      rows.forEach(function (row) {
        checkboxStates[row.symbol] = false;
      });
      renderTable();
    });

    $('#table').on('post-body.bs.table', function () {
      var data = $('#table').bootstrapTable('getData');
      isRestoringSelection = true;
      data.forEach(function (row, index) {
        if (checkboxStates[row.symbol]) {
          $('#table').bootstrapTable('check', index);
        }
      });
      isRestoringSelection = false;
    });
  }

  window.Lemmanaid.tableUI = {
    init: init,
    renderTable: renderTable,
    getSelectedRows: getSelectedRows,
    resetRows: resetRows,
  };
})();
