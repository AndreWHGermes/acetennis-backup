with open('/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css', 'a') as f:
    f.write("""

/* Равная высота скролл-блоков на мобильном */
@media (max-width: 781px) {
    .gbm-scroll,
    .gbm-scroll-sm {
        align-items: stretch;
    }
    .gbm-scroll > *,
    .gbm-scroll-sm > * {
        height: 100%;
        display: flex;
        flex-direction: column;
    }
    .gbm-scroll .wp-block-cover,
    .gbm-scroll-sm .wp-block-cover {
        min-height: 100% !important;
    }
}
""")
