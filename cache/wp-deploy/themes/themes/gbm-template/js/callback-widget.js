(() => {
	const root = document.querySelector('[data-callback-widget]');
	if (!root) {
		return;
	}

	const titleNode = root.querySelector('#callback-widget-title');
	const dialog = root.querySelector('.callback-widget__dialog');
	const closeTargets = root.querySelectorAll('[data-callback-close]');
	const triggerSelector = [
		'[data-callback-open]',
		'.js-callback-open',
		'a[href="#callback"]',
		'button[data-callback-open]',
		'.wp-block-button .wp-block-button__link:not([href])',
		'.wp-block-button .wp-block-button__link[href=""]',
		'.wp-block-button .wp-block-button__link[href="#"]',
		'.wp-block-button.is-style-outline .wp-block-button__link:not([href])',
		'.wp-block-button.is-style-outline .wp-block-button__link[href=""]',
		'.wp-block-button.is-style-outline .wp-block-button__link[href="#"]',
		'.wp-block-button.is-style-fill .wp-block-button__link:not([href])',
		'.wp-block-button.is-style-fill .wp-block-button__link[href=""]',
		'.wp-block-button.is-style-fill .wp-block-button__link[href="#"]',
		'.wp-block-button.is-style-text-link .wp-block-button__link:not([href])',
		'.wp-block-button.is-style-text-link .wp-block-button__link[href=""]',
		'.wp-block-button.is-style-text-link .wp-block-button__link[href="#"]',
	].join(', ');
	const triggers = document.querySelectorAll(triggerSelector);
	let lastActive = null;
	let bodyPaddingRight = '';
	const CLOSE_DURATION = 190;

	const getScrollbarWidth = () => {
		return Math.max(0, window.innerWidth - document.documentElement.clientWidth);
	};

	const openModal = (titleText) => {
		lastActive = document.activeElement;
		if (titleNode) {
			titleNode.textContent = titleText || 'Оставить заявку';
		}
		bodyPaddingRight = document.body.style.paddingRight || '';
		const scrollbarWidth = getScrollbarWidth();
		if (scrollbarWidth > 0) {
			document.body.style.paddingRight = `${scrollbarWidth}px`;
		}
		document.documentElement.style.setProperty('--callback-scrollbar-comp', `${scrollbarWidth}px`);
		root.classList.remove('is-closing');
		root.classList.add('is-open');
		root.hidden = false;
		document.body.classList.add('callback-widget-open');
		window.requestAnimationFrame(() => {
			const closeBtn = root.querySelector('.callback-widget__close');
			if (closeBtn) {
				closeBtn.focus();
			}
		});
	};

	const closeModal = () => {
		if (root.hidden || root.classList.contains('is-closing')) {
			return;
		}
		root.classList.remove('is-open');
		root.classList.add('is-closing');
		window.setTimeout(() => {
			root.hidden = true;
			root.classList.remove('is-closing');
		}, CLOSE_DURATION);
		document.body.classList.remove('callback-widget-open');
		document.body.style.paddingRight = bodyPaddingRight;
		document.documentElement.style.removeProperty('--callback-scrollbar-comp');
		if (lastActive && typeof lastActive.focus === 'function') {
			lastActive.focus();
		}
	};

	triggers.forEach((trigger) => {
		trigger.setAttribute('role', 'button');
		trigger.setAttribute('aria-haspopup', 'dialog');
		trigger.addEventListener('click', (event) => {
			event.preventDefault();
		const text = (trigger.getAttribute('data-callback-title') || trigger.textContent || '').trim();
		openModal(text);
	});
	});

	closeTargets.forEach((node) => {
		node.addEventListener('click', closeModal);
	});

	document.addEventListener('keydown', (event) => {
		if (root.hidden) {
			return;
		}

		if (event.key === 'Escape') {
			event.preventDefault();
			closeModal();
		}
	});

	document.addEventListener('click', (event) => {
		if (root.hidden) {
			return;
		}
		if (!dialog || dialog.contains(event.target)) {
			return;
		}
		if (event.target.closest('[data-callback-widget]')) {
			closeModal();
		}
	});
})();
