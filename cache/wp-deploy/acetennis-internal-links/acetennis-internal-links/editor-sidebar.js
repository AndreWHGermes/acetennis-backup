(function (wp, config) {
	if (!wp || !config) return;
	const el = wp.element.createElement;
	const useEffect = wp.element.useEffect;
	const useMemo = wp.element.useMemo;
	const useRef = wp.element.useRef;
	const useState = wp.element.useState;
	const registerPlugin = wp.plugins.registerPlugin;
	const PluginDocumentSettingPanel = wp.editor && wp.editor.PluginDocumentSettingPanel ? wp.editor.PluginDocumentSettingPanel : wp.editPost.PluginDocumentSettingPanel;
	const PanelRow = wp.components.PanelRow;
	const ToggleControl = wp.components.ToggleControl;
	const CheckboxControl = wp.components.CheckboxControl;
	const TextControl = wp.components.TextControl;
	const Notice = wp.components.Notice;
	const Spinner = wp.components.Spinner;
	const useSelect = wp.data.useSelect;
	const apiFetch = wp.apiFetch;
	if (!PluginDocumentSettingPanel) return;

	function buildDefaultState() {
		return {
			enabled: false,
			keywords: [],
			case_sensitive: !!config.defaults.default_case_sensitive,
			link_in_headings: !!config.defaults.default_link_in_headings,
			max_links_per_source: config.defaults.default_max_links_per_source,
			source_post_types: config.defaults.default_source_post_types.slice()
		};
	}

	function normalizeResponse(response) {
		return {
			enabled: !!response.enabled,
			keywords: Array.isArray(response.keywords) ? response.keywords : [],
			case_sensitive: !!response.case_sensitive,
			link_in_headings: !!response.link_in_headings,
			max_links_per_source: response.max_links_per_source || config.defaults.default_max_links_per_source,
			source_post_types: Array.isArray(response.source_post_types) && response.source_post_types.length ? response.source_post_types : config.defaults.default_source_post_types.slice()
		};
	}

	function InternalLinksSidebar() {
		const postType = useSelect(function (select) { return select('core/editor').getCurrentPostType(); }, []);
		const postId = useSelect(function (select) { return select('core/editor').getCurrentPostId(); }, []);
		const isSavingPost = useSelect(function (select) { return select('core/editor').isSavingPost(); }, []);
		const isAutosavingPost = useSelect(function (select) { return select('core/editor').isAutosavingPost(); }, []);
		const [state, setState] = useState(buildDefaultState());
		const [loading, setLoading] = useState(false);
		const [keywordsText, setKeywordsText] = useState('');
		const [syncing, setSyncing] = useState(false);
		const [message, setMessage] = useState('');
		const [error, setError] = useState('');
		const [loaded, setLoaded] = useState(false);
		const wasSavingRef = useRef(false);
		const dirtyRef = useRef(false);

		useEffect(function () {
			if (!postId || config.targetPostTypes.indexOf(postType) === -1) return;
			setLoading(true);
			setError('');
			setMessage('');
			apiFetch({ url: config.restBase + postId, headers: { 'X-WP-Nonce': config.nonce } }).then(function (response) {
				var normalized = normalizeResponse(response);
				setState(normalized);
				setKeywordsText(normalized.keywords.join('\n'));
				setLoaded(true);
				dirtyRef.current = false;
			}).catch(function (err) {
				setError((err && err.message) ? err.message : 'Failed to load internal link settings.');
			}).finally(function () {
				setLoading(false);
			});
		}, [postId, postType]);

		useEffect(function () {
			if (!loaded || !postId || config.targetPostTypes.indexOf(postType) === -1) return;
			if (isAutosavingPost) return;

			if (!wasSavingRef.current && isSavingPost) {
				wasSavingRef.current = true;
				if (dirtyRef.current) {
					setSyncing(true);
					setError('');
					setMessage('');
					apiFetch({
						url: config.restBase + postId,
						method: 'POST',
						headers: { 'X-WP-Nonce': config.nonce },
					data: Object.assign({}, state, { keywords: keywordsText.split(/\r?\n/).map(function(i){return i.trim();}).filter(Boolean) })
					}).then(function (response) {
					var normalized = normalizeResponse(response);
					setState(normalized);
					setKeywordsText(normalized.keywords.join('\n'));
						dirtyRef.current = false;
						setMessage('Internal links synced with post save.');
					}).catch(function (err) {
						setError((err && err.message) ? err.message : 'Failed to save internal link settings.');
					}).finally(function () {
						setSyncing(false);
					});
				}
			}

			if (wasSavingRef.current && !isSavingPost) {
				wasSavingRef.current = false;
			}
		}, [isSavingPost, isAutosavingPost, loaded, postId, postType, state, keywordsText]);

		if (config.targetPostTypes.indexOf(postType) === -1) return null;

		function patch(nextPatch) {
			dirtyRef.current = true;
			setState(Object.assign({}, state, nextPatch));
		}

		return el(PluginDocumentSettingPanel, { name:'acetennis-internal-links-sidebar', title:'Internal Links', className:'acetennis-internal-links-sidebar' },
			loading ? el(Spinner) : null,
			error ? el(Notice, { status:'error', isDismissible:true, onRemove:function(){setError('');} }, error) : null,
			message ? el(Notice, { status:'success', isDismissible:true, onRemove:function(){setMessage('');} }, message) : null,
			syncing ? el('p', { style:{ margin:'8px 0', opacity:0.75 } }, 'Syncing with plugin table...') : null,
			el(ToggleControl, { label:'Use this page as a link target', checked:!!state.enabled, onChange:function(v){ patch({ enabled:!!v }); } }),
			el('div', { style:{ marginBottom:'12px' } },
				el('label', { style:{ display:'block', fontWeight:'600', marginBottom:'6px' } }, 'Keywords'),
				el('textarea', {
					value: keywordsText,
					rows: 8,
					style: { width:'100%', resize:'vertical' },
					onChange: function(event){ dirtyRef.current = true; setKeywordsText(event.target.value); },
					onKeyDown: function(event){
						event.stopPropagation();
						if (event.key !== 'Enter') {
							return;
						}

						event.preventDefault();

						var field = event.target;
						var start = typeof field.selectionStart === 'number' ? field.selectionStart : field.value.length;
						var end = typeof field.selectionEnd === 'number' ? field.selectionEnd : field.value.length;
						var nextValue = field.value.slice(0, start) + '\n' + field.value.slice(end);
						setKeywordsText(nextValue);
						dirtyRef.current = true;
						window.requestAnimationFrame(function () {
							field.focus();
							field.selectionStart = field.selectionEnd = start + 1;
						});
					},
					onKeyPressCapture: function(event){ event.stopPropagation(); },
					onKeyUpCapture: function(event){ event.stopPropagation(); }
				}),
				el('p', { style:{ margin:'6px 0 0', opacity:0.75 } }, 'One keyword or phrase per line.')
			),
			el(ToggleControl, { label:'Match case exactly', checked:!!state.case_sensitive, onChange:function(v){ patch({ case_sensitive:!!v }); } }),
			el(ToggleControl, { label:'Allow links inside headings (h1-h6)', checked:!!state.link_in_headings, onChange:function(v){ patch({ link_in_headings:!!v }); } }),
			el(TextControl, { label:'Max links per source page', type:'number', min:1, max:20, value:String(state.max_links_per_source), onChange:function(v){ var n=parseInt(v,10); patch({ max_links_per_source:Number.isFinite(n)?Math.min(20,Math.max(1,n)):config.defaults.default_max_links_per_source }); } }),
			el(PanelRow, null, el('strong', null, 'Search on post types')),
			Object.keys(config.postTypes).map(function (k) { return el(CheckboxControl, { key:k, label:config.postTypes[k], checked:state.source_post_types.indexOf(k)!==-1, onChange:function(checked){ var next=state.source_post_types.slice(); if(checked&&next.indexOf(k)===-1) next.push(k); if(!checked) next=next.filter(function(i){return i!==k;}); if(!next.length) next=config.defaults.default_source_post_types.slice(); patch({ source_post_types:next }); } }); })
		);
	}

	registerPlugin('acetennis-internal-links-sidebar', { render:InternalLinksSidebar, icon:'admin-links' });
})(window.wp, window.AcetennisInternalLinksConfig);
