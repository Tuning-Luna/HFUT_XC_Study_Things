/* 课程文件浏览器：筛选、展开/折叠（渐进增强，无 JS 时仍可正常浏览） */
(function () {
  "use strict";

  function init(root) {
    var input = root.querySelector("[data-cf-search]");
    var result = root.querySelector("[data-cf-result]");
    var files = Array.prototype.slice.call(root.querySelectorAll("[data-cf-file]"));
    var folders = Array.prototype.slice.call(root.querySelectorAll("details[data-cf-folder]"));

    // 记录初始展开状态，清空筛选时恢复
    folders.forEach(function (folder) {
      folder.dataset.cfOpen = folder.open ? "1" : "0";
    });

    function setExpanded(open) {
      folders.forEach(function (folder) {
        folder.open = open;
        folder.dataset.cfOpen = open ? "1" : "0";
      });
    }

    function applyFilter() {
      var query = (input && input.value ? input.value : "").trim().toLowerCase();
      var tokens = query ? query.split(/\s+/) : [];
      var filtering = tokens.length > 0;
      var matched = 0;

      files.forEach(function (file) {
        var text = file.getAttribute("data-cf-keywords") || "";
        var visible = tokens.every(function (token) {
          return text.indexOf(token) !== -1;
        });
        file.hidden = !visible;
        if (visible) {
          matched += 1;
        }
      });

      folders.forEach(function (folder) {
        var hasVisibleFile = folder.querySelector("[data-cf-file]:not([hidden])") !== null;
        folder.hidden = filtering && !hasVisibleFile;
        if (filtering) {
          folder.open = hasVisibleFile;
        } else {
          folder.open = folder.dataset.cfOpen === "1";
        }
      });

      if (result) {
        result.hidden = !filtering;
        if (filtering) {
          result.textContent = matched
            ? "筛选结果：" + matched + " / " + files.length + " 个文件"
            : "未找到匹配的文件";
        }
      }
    }

    if (input) {
      input.addEventListener("input", applyFilter);
      input.addEventListener("search", applyFilter);
    }

    root.querySelectorAll("[data-cf-toggle]").forEach(function (button) {
      button.addEventListener("click", function () {
        setExpanded(button.getAttribute("data-cf-toggle") === "open");
      });
    });
  }

  function boot() {
    document.querySelectorAll("[data-course-files]").forEach(function (root) {
      if (root.dataset.cfReady) {
        return;
      }
      root.dataset.cfReady = "1";
      init(root);
    });
  }

  // Material 的 instant navigation 不会重新触发 DOMContentLoaded，需通过 document$ 订阅
  if (typeof document$ !== "undefined" && typeof document$.subscribe === "function") {
    document$.subscribe(boot);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
