--
-- PostgreSQL database dump
--

-- Dumped from database version 16.9 (Debian 16.9-1.pgdg110+1)
-- Dumped by pg_dump version 16.9 (Debian 16.9-1.pgdg110+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: agent_events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agent_events (
    id integer NOT NULL,
    agent_id integer,
    project_id integer,
    event_type text NOT NULL,
    payload jsonb,
    created_at timestamp with time zone DEFAULT now(),
    processed boolean DEFAULT false
);


--
-- Name: agent_events_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.agent_events_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: agent_events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.agent_events_id_seq OWNED BY public.agent_events.id;


--
-- Name: agents; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agents (
    id integer NOT NULL,
    name text NOT NULL,
    emoji text,
    role text,
    profile_name text,
    status text DEFAULT 'active'::text,
    last_heartbeat timestamp with time zone,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: agents_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.agents_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: agents_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.agents_id_seq OWNED BY public.agents.id;


--
-- Name: finance; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.finance (
    id integer NOT NULL,
    project_id integer,
    type text NOT NULL,
    amount numeric,
    currency text DEFAULT 'RUB'::text,
    description text,
    recorded_at timestamp with time zone DEFAULT now()
);


--
-- Name: finance_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.finance_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: finance_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.finance_id_seq OWNED BY public.finance.id;


--
-- Name: metrics; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.metrics (
    id integer NOT NULL,
    project_id integer,
    metric_name text NOT NULL,
    metric_value numeric,
    recorded_at timestamp with time zone DEFAULT now()
);


--
-- Name: metrics_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.metrics_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: metrics_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.metrics_id_seq OWNED BY public.metrics.id;


--
-- Name: projects; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.projects (
    id integer NOT NULL,
    name text NOT NULL,
    description text,
    status text DEFAULT 'active'::text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: projects_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.projects_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: projects_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.projects_id_seq OWNED BY public.projects.id;


--
-- Name: skills_registry; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.skills_registry (
    id integer NOT NULL,
    name text NOT NULL,
    type text NOT NULL,
    status text DEFAULT 'active'::text,
    agent_id integer,
    prompt_ref text,
    metrics_ref text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: skills_registry_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.skills_registry_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: skills_registry_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.skills_registry_id_seq OWNED BY public.skills_registry.id;


--
-- Name: tasks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tasks (
    id integer NOT NULL,
    project_id integer,
    agent_id integer,
    title text NOT NULL,
    status text DEFAULT 'pending'::text,
    priority integer DEFAULT 0,
    metrics jsonb,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: tasks_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tasks_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: tasks_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.tasks_id_seq OWNED BY public.tasks.id;


--
-- Name: agent_events id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_events ALTER COLUMN id SET DEFAULT nextval('public.agent_events_id_seq'::regclass);


--
-- Name: agents id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agents ALTER COLUMN id SET DEFAULT nextval('public.agents_id_seq'::regclass);


--
-- Name: finance id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.finance ALTER COLUMN id SET DEFAULT nextval('public.finance_id_seq'::regclass);


--
-- Name: metrics id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.metrics ALTER COLUMN id SET DEFAULT nextval('public.metrics_id_seq'::regclass);


--
-- Name: projects id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.projects ALTER COLUMN id SET DEFAULT nextval('public.projects_id_seq'::regclass);


--
-- Name: skills_registry id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.skills_registry ALTER COLUMN id SET DEFAULT nextval('public.skills_registry_id_seq'::regclass);


--
-- Name: tasks id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tasks ALTER COLUMN id SET DEFAULT nextval('public.tasks_id_seq'::regclass);


--
-- Data for Name: agent_events; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.agent_events (id, agent_id, project_id, event_type, payload, created_at, processed) FROM stdin;
1	\N	\N	key_verification	{"key": "ea01", "type": "api_key", "agent": "master-keys", "status": "error", "message": "HTTP 401: Invalid token", "provider": "eastai"}	2026-06-19 03:04:51.645056+00	t
2	\N	\N	key_verification	{"key": "ds01", "type": "api_key", "agent": "master-keys", "status": "error", "message": "HTTP 401: Authentication Fails, api key invalid", "provider": "deepseek"}	2026-06-19 03:04:59.765442+00	t
3	\N	\N	key_verification	{"key": "tg_main", "type": "bot_token", "agent": "master-keys", "status": "error", "message": "HTTP 404: Bot token invalid", "provider": "telegram"}	2026-06-19 03:04:59.767481+00	t
4	\N	\N	key_verification	{"key": "tg_office", "type": "bot_token", "agent": "master-keys", "status": "error", "message": "HTTP 404: Bot token invalid", "provider": "telegram"}	2026-06-19 03:04:59.768218+00	t
5	\N	\N	key_verification	{"key": "gh01", "type": "api_key", "agent": "master-keys", "status": "error", "message": "HTTP 401: Bad credentials", "provider": "github"}	2026-06-19 03:04:59.769048+00	t
6	\N	\N	key_verification	{"key": "gh02", "type": "api_key", "agent": "master-keys", "status": "ok", "message": "Key works", "provider": "github"}	2026-06-19 03:04:59.769702+00	t
\.


--
-- Data for Name: agents; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.agents (id, name, emoji, role, profile_name, status, last_heartbeat, created_at) FROM stdin;
1	Гермес	🤖	Оркестратор	default	active	\N	2026-06-18 13:07:26.862727+00
2	Мастер Ключей	🔑	Безопасность и доступы	master-keys	active	\N	2026-06-18 13:07:26.862727+00
3	Хранитель	📜	Память и обучение	keeper	active	\N	2026-06-18 13:07:26.862727+00
4	Скаут	🔍	Исследование и поиск	scout	active	\N	2026-06-18 13:07:26.862727+00
5	Главный Программист	👨‍💻	Архитектура и ТЗ (Cloud Code + DeepSeek V4 Pro)	chief-programmer	active	\N	2026-06-18 13:07:26.862727+00
6	RLM Аналитик	🔬	Рекурсивный анализ данных (RLM-движок)	rlm-analyst	active	\N	2026-06-19 23:34:27.317936+00
7	FreeBuff Редактор	✏️	Быстрая правка кода (мультиагентный)	freebuff-editor	active	\N	2026-06-19 23:34:28.736389+00
8	Копирайтер	✍️	Автор контента и SEO-текстов	copywriter	active	\N	2026-06-19 23:40:15.484477+00
9	Дизайнер	🎨	Design Director — визуал и UX/UI	designer	active	\N	2026-06-19 23:40:16.751222+00
\.


--
-- Data for Name: finance; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.finance (id, project_id, type, amount, currency, description, recorded_at) FROM stdin;
\.


--
-- Data for Name: metrics; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.metrics (id, project_id, metric_name, metric_value, recorded_at) FROM stdin;
1	1	page_size_bytes	8525	2026-06-18 13:43:17.340326+00
2	1	sections_count	7	2026-06-18 13:43:18.007097+00
3	1	deploy_time_minutes	15	2026-06-18 13:43:18.530096+00
4	1	quality_gate_passed	1	2026-06-18 13:43:18.989695+00
5	1	key_verification.eastai.ea01	0	2026-06-19 03:04:51+00
6	1	key_verification.deepseek.ds01	0	2026-06-19 03:04:59+00
7	1	key_verification.telegram.tg_main	0	2026-06-19 03:04:59+00
8	1	key_verification.telegram.tg_office	0	2026-06-19 03:04:59+00
9	1	key_verification.github.gh01	0	2026-06-19 03:04:59+00
10	1	key_verification.github.gh02	1	2026-06-19 03:04:59+00
\.


--
-- Data for Name: projects; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.projects (id, name, description, status, created_at, updated_at) FROM stdin;
1	Тестовый проект	Первый проект для проверки конвейера Бизнес-Машины	active	2026-06-18 13:32:59.498567+00	2026-06-18 13:32:59.498567+00
\.


--
-- Data for Name: skills_registry; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.skills_registry (id, name, type, status, agent_id, prompt_ref, metrics_ref, created_at, updated_at) FROM stdin;
1	Копирайтинг	subagent	active	\N	/opt/data/profiles/shared/prompts/copywriting.md	\N	2026-06-18 13:32:22.127568+00	2026-06-18 13:32:22.127568+00
2	Дизайн	subagent	active	\N	/opt/data/profiles/shared/prompts/design.md	\N	2026-06-18 13:32:22.736385+00	2026-06-18 13:32:22.736385+00
3	Рекламщик	subagent	proposed	\N	/opt/data/profiles/shared/prompts/advertiser.md	\N	2026-06-18 13:32:23.127088+00	2026-06-18 13:32:23.127088+00
4	CRM	protocol	active	\N	PostgreSQL: projects+tasks+finance+metrics	\N	2026-06-18 13:33:00.670255+00	2026-06-18 13:33:00.670255+00
\.


--
-- Data for Name: tasks; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.tasks (id, project_id, agent_id, title, status, priority, metrics, created_at, updated_at) FROM stdin;
1	1	5	Спроектировать лендинг	completed	1	\N	2026-06-18 13:32:59.907012+00	2026-06-18 13:43:19.748117+00
\.


--
-- Name: agent_events_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.agent_events_id_seq', 6, true);


--
-- Name: agents_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.agents_id_seq', 9, true);


--
-- Name: finance_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.finance_id_seq', 1, false);


--
-- Name: metrics_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.metrics_id_seq', 10, true);


--
-- Name: projects_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.projects_id_seq', 1, true);


--
-- Name: skills_registry_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.skills_registry_id_seq', 4, true);


--
-- Name: tasks_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.tasks_id_seq', 1, true);


--
-- Name: agent_events agent_events_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_events
    ADD CONSTRAINT agent_events_pkey PRIMARY KEY (id);


--
-- Name: agents agents_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agents
    ADD CONSTRAINT agents_name_key UNIQUE (name);


--
-- Name: agents agents_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agents
    ADD CONSTRAINT agents_pkey PRIMARY KEY (id);


--
-- Name: agents agents_profile_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agents
    ADD CONSTRAINT agents_profile_name_key UNIQUE (profile_name);


--
-- Name: finance finance_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.finance
    ADD CONSTRAINT finance_pkey PRIMARY KEY (id);


--
-- Name: metrics metrics_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.metrics
    ADD CONSTRAINT metrics_pkey PRIMARY KEY (id);


--
-- Name: projects projects_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.projects
    ADD CONSTRAINT projects_pkey PRIMARY KEY (id);


--
-- Name: skills_registry skills_registry_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.skills_registry
    ADD CONSTRAINT skills_registry_name_key UNIQUE (name);


--
-- Name: skills_registry skills_registry_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.skills_registry
    ADD CONSTRAINT skills_registry_pkey PRIMARY KEY (id);


--
-- Name: tasks tasks_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tasks
    ADD CONSTRAINT tasks_pkey PRIMARY KEY (id);


--
-- Name: finance finance_project_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.finance
    ADD CONSTRAINT finance_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.projects(id);


--
-- Name: metrics metrics_project_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.metrics
    ADD CONSTRAINT metrics_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.projects(id);


--
-- Name: tasks tasks_project_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tasks
    ADD CONSTRAINT tasks_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.projects(id);


--
-- PostgreSQL database dump complete
--

