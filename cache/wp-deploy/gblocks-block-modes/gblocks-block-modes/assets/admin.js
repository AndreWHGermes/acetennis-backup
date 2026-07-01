(function () {
	if (typeof window.gbmAdminData !== 'object' || !window.gbmAdminData.ajaxUrl) {
		return;
	}

	var config = window.gbmAdminData;
	var pageRoot = document.querySelector('.gbm-admin-page');

	if (!pageRoot) {
		return;
	}

	pageRoot.querySelectorAll('form.gbm-delete-form[onsubmit]').forEach(function (form) {
		form.removeAttribute('onsubmit');
	});

	function ensureNoticeContainer() {
		var container = document.getElementById('gbm-ajax-notices');
		if (container) {
			return container;
		}

		container = document.createElement('div');
		container.id = 'gbm-ajax-notices';
		var firstCard = pageRoot.querySelector('.gbm-card');
		if (firstCard) {
			pageRoot.insertBefore(container, firstCard);
		} else {
			pageRoot.appendChild(container);
		}
		return container;
	}

	function showNotice(type, message) {
		var container = ensureNoticeContainer();
		var notice = document.createElement('div');
		notice.className = 'notice ' + (type === 'error' ? 'notice-error' : 'notice-success') + ' is-dismissible';
		notice.innerHTML = '<p>' + message + '</p>';
		container.innerHTML = '';
		container.appendChild(notice);
	}

	function setBusy(form, isBusy) {
		if (!form) {
			return;
		}
		form.classList.toggle('gbm-is-busy', isBusy);
		var controls = form.querySelectorAll('button, input[type="submit"], input[type="button"]');
		controls.forEach(function (el) {
			el.disabled = !!isBusy;
		});
	}

	function parseRowHtml(rowHtml) {
		var parser = new DOMParser();
		var doc = parser.parseFromString('<table><tbody>' + rowHtml + '</tbody></table>', 'text/html');
		return doc.querySelector('tr');
	}

	function getGroupsContainer() {
		var container = pageRoot.querySelector('#gbm-groups');
		if (container) {
			return container;
		}

		var cards = pageRoot.querySelectorAll('.gbm-card');
		var modesCard = cards.length ? cards[cards.length - 1] : null;
		if (!modesCard) {
			return null;
		}

		var emptyMessage = modesCard.querySelector('p');
		if (emptyMessage) {
			emptyMessage.remove();
		}

		container = document.createElement('div');
		container.id = 'gbm-groups';
		modesCard.appendChild(container);

		return container;
	}

	function getBlockLabel(blockName) {
		if (config.blockLabels && config.blockLabels[blockName]) {
			return config.blockLabels[blockName];
		}
		return blockName;
	}

	function createGroupSection(blockName) {
		var container = getGroupsContainer();
		if (!container) {
			return null;
		}

		var section = document.createElement('div');
		section.className = 'gbm-modes-group';
		section.setAttribute('data-block-name', blockName);
		section.innerHTML =
			'<h3 class="gbm-group-title"></h3>' +
			'<table class="widefat striped gbm-table">' +
			'<thead><tr>' +
			'<th class="column-id">ID</th>' +
			'<th>Блок</th>' +
			'<th>Название настройки</th>' +
			'<th>Название режима</th>' +
			'<th>CSS-класс</th>' +
			'<th>Порядок</th>' +
			'<th class="column-active">Активен</th>' +
			'<th class="column-actions">Действия</th>' +
			'</tr></thead>' +
			'<tbody class="gbm-modes-table-body"></tbody>' +
			'</table>';

		var title = section.querySelector('.gbm-group-title');
		title.textContent = getBlockLabel(blockName);
		container.appendChild(section);

		return section;
	}

	function getOrCreateGroupSection(blockName) {
		var container = getGroupsContainer();
		if (!container) {
			return null;
		}

		var selector = '.gbm-modes-group[data-block-name="' + CSS.escape(blockName) + '"]';
		var section = container.querySelector(selector);
		return section || createGroupSection(blockName);
	}

	function getRowBlockName(row) {
		if (!row) {
			return '';
		}
		var select = row.querySelector('select[name="block_name"]');
		return select && select.value ? select.value : (row.getAttribute('data-block-name') || '');
	}

	function appendRowToProperGroup(rowNode) {
		var blockName = getRowBlockName(rowNode);
		if (!blockName) {
			return;
		}
		rowNode.setAttribute('data-block-name', blockName);
		var section = getOrCreateGroupSection(blockName);
		if (!section) {
			return;
		}
		var tbody = section.querySelector('.gbm-modes-table-body');
		tbody.appendChild(rowNode);
	}

	function removeEmptyGroup(section) {
		if (!section) {
			return;
		}
		var hasRows = section.querySelector('.gbm-modes-table-body tr[data-row-id]');
		if (!hasRows) {
			section.remove();
		}
	}

	function placeOrReplaceRow(existingRow, rowNode) {
		if (existingRow) {
			var oldSection = existingRow.closest('.gbm-modes-group');
			existingRow.remove();
			removeEmptyGroup(oldSection);
		}

		appendRowToProperGroup(rowNode);
	}

	function getMessage(key, fallback) {
		if (config.messages && config.messages[key]) {
			return config.messages[key];
		}
		return fallback;
	}

	function sendForm(form, actionName) {
		var formData = new FormData(form);
		formData.set('action', actionName);

		return fetch(config.ajaxUrl, {
			method: 'POST',
			credentials: 'same-origin',
			body: formData
		}).then(function (response) {
			return response.json().catch(function () {
				return { success: false, data: { message: getMessage('error', 'Request failed.') } };
			});
		});
	}

	pageRoot.addEventListener('submit', function (event) {
		var saveForm = event.target.closest('form');
		if (!saveForm) {
			return;
		}

		var actionInput = saveForm.querySelector('input[name="action"]');
		if (!actionInput) {
			return;
		}

		if (actionInput.value === 'gbm_save_mode') {
			event.preventDefault();
			var saveRequest = sendForm(saveForm, 'gbm_save_mode');
			setBusy(saveForm, true);

			saveRequest.then(function (payload) {
				if (!payload || !payload.success) {
					var key = payload && payload.data && payload.data.message ? payload.data.message : 'error';
					showNotice('error', getMessage(key, getMessage('error', 'Request failed.')));
					return;
				}

				var data = payload.data || {};
				var rowHtml = data.row_html || '';
				var rowId = String(data.id || '');
				var rowNode = rowHtml ? parseRowHtml(rowHtml) : null;
				var idInput = saveForm.querySelector('input[name="id"]');
				var isCreate = !idInput || !idInput.value;

				if (rowNode) {
					var existing = saveForm.closest('tr');
					if (!existing && rowId) {
						existing = pageRoot.querySelector('tr[data-row-id="' + rowId + '"]');
					}
					placeOrReplaceRow(existing, rowNode);
				}

				if (isCreate) {
					saveForm.reset();
					var activeCheckbox = saveForm.querySelector('input[name="is_active"]');
					if (activeCheckbox) {
						activeCheckbox.checked = true;
					}
				}

				showNotice('success', getMessage(data.status || 'updated', getMessage('updated', 'Saved.')));
			}).catch(function () {
				showNotice('error', getMessage('error', 'Request failed.'));
			}).finally(function () {
				setBusy(saveForm, false);
			});
		}

		if (actionInput.value === 'gbm_delete_mode') {
			event.preventDefault();
			if (!window.confirm(config.confirm || 'Delete this mode?')) {
				return;
			}

			var deleteRequest = sendForm(saveForm, 'gbm_delete_mode');
			setBusy(saveForm, true);
			deleteRequest.then(function (payload) {
				if (!payload || !payload.success) {
					showNotice('error', getMessage('error', 'Request failed.'));
					return;
				}

				var data = payload.data || {};
				var rowId = String(data.id || '');
				var row = saveForm.closest('tr');
				if (!row && rowId) {
					row = pageRoot.querySelector('tr[data-row-id="' + rowId + '"]');
				}
				if (row) {
					var section = row.closest('.gbm-modes-group');
					row.remove();
					removeEmptyGroup(section);
				}

				showNotice('success', getMessage(data.status || 'deleted', getMessage('deleted', 'Deleted.')));
			}).catch(function () {
				showNotice('error', getMessage('error', 'Request failed.'));
			}).finally(function () {
				setBusy(saveForm, false);
			});
		}
	});
})();
