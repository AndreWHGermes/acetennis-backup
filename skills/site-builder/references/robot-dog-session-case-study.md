# Robot Dog Rental — session case study (21.06.2026)

## What went wrong
1. Started with architecture instead of product research → user corrected
2. Designed dark theme without reason → rejected "ничего не видно"
3. Used standard template structure → rejected "шаблон"  
4. Added opacity:0 + IntersectionObserver → blocks invisible
5. Did everything myself instead of delegating → "почему опять ты один работаешь?"

## What worked
- Scout research via delegate_task (10 competitors found)
- Designer via delegate_task (Paper Circuit concept)
- Copywriter via delegate_task (SEO texts)
- Chief Programmer via delegate_task (HTML build)
- Multi-agent workflow → faster iterations
- Yandex Disk API for file download (cloud-api.yandex.net/v1/disk/public/resources/download)

## Key lessons applied
- Product research BEFORE architecture
- Light theme as default (dark only on explicit request)
- Unique DOM structure per project (not just different colors)
- Blocks visible by default (opacity:1), animation as enhancement
- delegate_task context must include: history of rejections, design trends, competitor research
