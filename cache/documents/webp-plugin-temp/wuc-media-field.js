/**
 * WebP Upload Converter — Media Uploader custom title field
 * Adds a text input before upload. Value used for:
 * file name, attachment title, alt text.
 *
 * For plupload (Media Library, Media Modal):
 *   - Syncs value from DOM field to multipart_params every 300ms
 *   - Hooks BeforeUpload for insurance
 *
 * For Gutenberg REST API:
 *   - Intercepts mediaUpload filter to prompt for title
 *   - Stores result in window.wucLastTitle
 *   - apiFetch middleware appends stored value to FormData
 */
(function ($) {
  'use strict';

  var FIELD_ID = 'wuc-custom-title';
  var SYNC_INTERVAL = 300;

  // Global value storage (used by both DOM field and Gutenberg prompt)
  window.wucLastTitle = '';

  function getVal() {
    // 1. Try DOM field (Media Library / Media Modal)
    var el = document.getElementById(FIELD_ID);
    if (el && el.value.trim()) return el.value.trim();
    // 2. Fallback to globally stored value (Gutenberg prompt)
    if (window.wucLastTitle) return window.wucLastTitle;
    return '';
  }

  function fieldHTML() {
    return (
      '<div class="wuc-title-section" style="background:#f0f6fc;padding:10px 12px;margin:0 0 12px;border:1px solid #c5d9ed;border-radius:4px;">' +
        '<label for="' + FIELD_ID + '" style="display:block;margin-bottom:4px;font-weight:600;">' +
          (window.wucL10n ? wucL10n.label : 'Image title') +
        '</label>' +
        '<input type="text" id="' + FIELD_ID + '" style="width:100%;padding:7px 8px;border:1px solid #8c8f94;border-radius:4px;"' +
          ' placeholder="' + (window.wucL10n ? wucL10n.placeholder : 'Leave empty') + '" />' +
        '<p class="description" style="margin:4px 0 0;font-size:12px;color:#646970;">' +
          (window.wucL10n ? wucL10n.description : 'Sets file name, title, and alt') +
        '</p>' +
      '</div>'
    );
  }

  // ============= INJECT FIELD =============

  function injectField() {
    if (document.getElementById(FIELD_ID)) return;

    if ($('.uploader-inline .media-uploader').length) {
      $('.uploader-inline .media-uploader').before(fieldHTML());
    } else if ($('.uploader-inline .instructions').length) {
      $('.uploader-inline .instructions').after(fieldHTML());
    } else if ($('.uploader-inline').length) {
      $('.uploader-inline').before(fieldHTML());
    } else if ($('#media-upload-form').length) {
      $('#media-upload-form').prepend(fieldHTML());
    }
  }

  $(injectField);

  $(document).on('click', '.page-title-action, .media-menu-item, .upload-view-toggle', function () {
    setTimeout(injectField, 300);
  });

  if (window.wp && wp.media && wp.media.editor) {
    var origOpen = wp.media.editor.open;
    wp.media.editor.open = function (editor) {
      var frame = origOpen.call(this, editor);
      setTimeout(injectField, 300);
      return frame;
    };
  }

  // ============= PLUPLOAD (Media Library / Modal) =============

  function syncToPlupload(up) {
    if (!up || !up.settings || !up.settings.multipart_params) return;
    var val = getVal();
    if (val) {
      up.settings.multipart_params.wuc_custom_title = val;
    } else {
      delete up.settings.multipart_params.wuc_custom_title;
    }
  }

  setInterval(function () {
    if (window.wp && wp.Uploader && wp.Uploader.uploader) {
      syncToPlupload(wp.Uploader.uploader);
    }
  }, SYNC_INTERVAL);

  function hookPlupload(up) {
    if (!up || typeof up.bind !== 'function') return;
    up.bind('BeforeUpload', function () {
      var val = getVal();
      if (val && up.settings && up.settings.multipart_params) {
        up.settings.multipart_params.wuc_custom_title = val;
      }
    });
  }

  function init() {
    if (window.wp && wp.Uploader && wp.Uploader.uploader) {
      hookPlupload(wp.Uploader.uploader);
      return true;
    }
    return false;
  }

  if (!init()) {
    var check = setInterval(function () {
      if (init()) clearInterval(check);
    }, 500);
  }

  if (window.wp && wp.Uploader) {
    var origWpUploader = wp.Uploader;
    wp.Uploader = function (opts) {
      var up = new origWpUploader(opts);
      if (up.uploader) hookPlupload(up.uploader);
      return up;
    };
    wp.Uploader.prototype = origWpUploader.prototype;
    var keys = Object.keys(origWpUploader);
    for (var k = 0; k < keys.length; k++) {
      wp.Uploader[keys[k]] = origWpUploader[keys[k]];
    }
    wp.Uploader.uploader = origWpUploader.uploader;
  }

  // ============= GUTENBERG REST API =============
  // apiFetch middleware appends stored value to any wp/v2/media POST

  if (window.wp && wp.apiFetch && wp.apiFetch.use) {
    wp.apiFetch.use(function (options, next) {
      if (
        options.path &&
        options.path.indexOf('wp/v2/media') !== -1 &&
        (!options.method || options.method === 'POST')
      ) {
        var val = getVal();
        if (val && options.data) {
          if (options.data instanceof FormData) {
            options.data.append('wuc_custom_title', val);
          } else {
            options.data.wuc_custom_title = val;
          }
        }
      }
      return next(options);
    });
  }

  // ============= GUTENBERG MEDIA UPLOAD FILTER =============
  // Intercepts Gutenberg's upload flow to prompt for title

  if (window.wp && wp.hooks && wp.hooks.addFilter) {
    wp.hooks.addFilter('mediaUpload', 'wuc-media-field', function (upload) {
      return function (files, options) {
        var title = window.prompt(
          window.wucL10n ? wucL10n.gutenbergPrompt : 'Enter image title (or leave empty):',
          ''
        );
        window.wucLastTitle = (title && title.trim()) ? title.trim() : '';
        return upload(files, options);
      };
    });
  }
})(jQuery);
