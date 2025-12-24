-- WARNING: This schema is for context only and is not meant to be run.
-- Table order and constraints may not be valid for execution.

CREATE TABLE public.body_parts (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  name text NOT NULL UNIQUE,
  CONSTRAINT body_parts_pkey PRIMARY KEY (id)
);
CREATE TABLE public.body_weights (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  user_id uuid,
  weight_kg double precision NOT NULL,
  recorded_at timestamp with time zone DEFAULT now(),
  CONSTRAINT body_weights_pkey PRIMARY KEY (id),
  CONSTRAINT body_weights_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id)
);
CREATE TABLE public.exercise_body_parts (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  exercise_id uuid,
  body_part_id uuid,
  is_primary boolean DEFAULT true,
  CONSTRAINT exercise_body_parts_pkey PRIMARY KEY (id),
  CONSTRAINT exercise_body_parts_exercise_id_fkey FOREIGN KEY (exercise_id) REFERENCES public.exercises(id),
  CONSTRAINT exercise_body_parts_body_part_id_fkey FOREIGN KEY (body_part_id) REFERENCES public.body_parts(id)
);
CREATE TABLE public.exercise_types (
  code text NOT NULL,
  name text NOT NULL,
  use_body_weight boolean DEFAULT false,
  CONSTRAINT exercise_types_pkey PRIMARY KEY (code)
);
CREATE TABLE public.exercises (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  user_id uuid,
  name text NOT NULL,
  exercise_type_code text,
  equipment_type text,
  is_verified boolean DEFAULT false,
  CONSTRAINT exercises_pkey PRIMARY KEY (id),
  CONSTRAINT exercises_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id),
  CONSTRAINT exercises_exercise_type_code_fkey FOREIGN KEY (exercise_type_code) REFERENCES public.exercise_types(code)
);
CREATE TABLE public.profiles (
  id uuid NOT NULL,
  email text,
  username text,
  created_at timestamp with time zone DEFAULT now(),
  CONSTRAINT profiles_pkey PRIMARY KEY (id),
  CONSTRAINT profiles_id_fkey FOREIGN KEY (id) REFERENCES auth.users(id)
);
CREATE TABLE public.user_goals (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  user_id uuid,
  goal_type text,
  target_body_part_id uuid,
  created_at timestamp with time zone DEFAULT now(),
  CONSTRAINT user_goals_pkey PRIMARY KEY (id),
  CONSTRAINT user_goals_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id),
  CONSTRAINT user_goals_target_body_part_id_fkey FOREIGN KEY (target_body_part_id) REFERENCES public.body_parts(id)
);
CREATE TABLE public.workout_sessions (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  user_id uuid,
  template_id uuid,
  started_at timestamp with time zone DEFAULT now(),
  completed_at timestamp with time zone,
  status text DEFAULT 'in_progress'::text,
  CONSTRAINT workout_sessions_pkey PRIMARY KEY (id),
  CONSTRAINT workout_sessions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id),
  CONSTRAINT workout_sessions_template_id_fkey FOREIGN KEY (template_id) REFERENCES public.workout_templates(id)
);
CREATE TABLE public.workout_sets (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  session_id uuid,
  exercise_id uuid,
  set_number integer NOT NULL,
  reps integer,
  weight double precision,
  rest_time integer,
  completed_at timestamp with time zone,
  CONSTRAINT workout_sets_pkey PRIMARY KEY (id),
  CONSTRAINT workout_sets_session_id_fkey FOREIGN KEY (session_id) REFERENCES public.workout_sessions(id),
  CONSTRAINT workout_sets_exercise_id_fkey FOREIGN KEY (exercise_id) REFERENCES public.exercises(id)
);
CREATE TABLE public.workout_template_exercises (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  template_id uuid,
  exercise_id uuid,
  order integer NOT NULL,
  default_sets integer,
  default_reps integer,
  default_weight double precision,
  default_rest_time integer,
  CONSTRAINT workout_template_exercises_pkey PRIMARY KEY (id),
  CONSTRAINT workout_template_exercises_template_id_fkey FOREIGN KEY (template_id) REFERENCES public.workout_templates(id),
  CONSTRAINT workout_template_exercises_exercise_id_fkey FOREIGN KEY (exercise_id) REFERENCES public.exercises(id)
);
CREATE TABLE public.workout_templates (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  user_id uuid,
  name text NOT NULL,
  CONSTRAINT workout_templates_pkey PRIMARY KEY (id),
  CONSTRAINT workout_templates_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id)
);