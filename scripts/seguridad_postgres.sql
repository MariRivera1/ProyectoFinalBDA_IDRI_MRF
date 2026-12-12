
-- SEGURIDAD A NIVEL DE BASE DE DATOS - CAFETERÍA AROMITZ (POSTGRESQL)


-- 1. Vista segura para validar login sin exponer salarios ni domicilios
CREATE OR REPLACE VIEW public.vw_empleados_login AS
SELECT
    id_empleado,
    curp,
    (nombre).primer_nombre AS primer_nombre,
    (nombre).apellidop AS apellidop,
    (nombre).apellidom AS apellidom,
    rol,
    activo
FROM public.empleados
WHERE activo = true;

-- 2. Creación de roles de grupo (sin inicio de sesión directo)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'rol_aromitz_login') THEN
        CREATE ROLE rol_aromitz_login NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'rol_aromitz_cajero') THEN
        CREATE ROLE rol_aromitz_cajero NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'rol_aromitz_gerente') THEN
        CREATE ROLE rol_aromitz_gerente NOLOGIN;
    END IF;
END
$$;

-- Otorgar CONNECT automáticamente a la base de datos actual (sin importar cómo se llame)
DO $$
DECLARE
    bd_actual text := current_database();
BEGIN
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO rol_aromitz_login;', bd_actual);
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO rol_aromitz_cajero;', bd_actual);
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO rol_aromitz_gerente;', bd_actual);
END
$$;

-- 3. Privilegios para ROL LOGIN (solo consulta la vista de acceso)
GRANT USAGE ON SCHEMA public TO rol_aromitz_login;
GRANT SELECT ON public.vw_empleados_login TO rol_aromitz_login;

-- 4. Privilegios para ROL CAJERO (principio de mínimo privilegio)
-- Opera pedidos, actualiza stock y lee el catálogo; NO puede modificar empleados ni precios
GRANT USAGE ON SCHEMA public TO rol_aromitz_cajero;

GRANT SELECT ON public.vw_empleados_login TO rol_aromitz_cajero;
GRANT SELECT, UPDATE (stock_unidades) ON public.bebidas_calientes, public.bebidas_frias, public.reposteria TO rol_aromitz_cajero;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.pedidos, public.detalle_pedido TO rol_aromitz_cajero;
GRANT USAGE, SELECT ON SEQUENCE public.pedidos_id_pedido_seq, public.detalle_pedido_id_detalle_seq TO rol_aromitz_cajero;
GRANT EXECUTE ON PROCEDURE public.sp_registrar_pedido_cafe(int, varchar, varchar, int, int, numeric, varchar) TO rol_aromitz_cajero;

-- 5. Privilegios para ROL GERENTE (control operativo completo sobre el esquema public)
GRANT USAGE ON SCHEMA public TO rol_aromitz_gerente;
GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA public TO rol_aromitz_gerente;
GRANT USAGE, SELECT, UPDATE ON ALL SEQUENCES IN SCHEMA public TO rol_aromitz_gerente;
GRANT EXECUTE ON ALL PROCEDURES IN SCHEMA public TO rol_aromitz_gerente;

-- 6. Usuarios de conexión de la aplicación Python
DROP USER IF EXISTS usr_login_aromitz;
CREATE USER usr_login_aromitz WITH PASSWORD 'Login_Aromitz_2026!';
GRANT rol_aromitz_login TO usr_login_aromitz;

DROP USER IF EXISTS usr_cajero_aromitz;
CREATE USER usr_cajero_aromitz WITH PASSWORD 'Cajero_Aromitz_2026!';
GRANT rol_aromitz_cajero TO usr_cajero_aromitz;

DROP USER IF EXISTS usr_gerente_aromitz;
CREATE USER usr_gerente_aromitz WITH PASSWORD 'Gerente_Aromitz_2026!';
GRANT rol_aromitz_gerente TO usr_gerente_aromitz;

-- 7. Transferir propiedad de tablas y secuencias a rol_aromitz_gerente
-- Necesario para permitir TRUNCATE / RESTART IDENTITY al cargar el CSV
DO $$
DECLARE
    r RECORD;
BEGIN
    FOR r IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' LOOP
        EXECUTE 'ALTER TABLE public.' || quote_ident(r.tablename) || ' OWNER TO rol_aromitz_gerente;';
    END LOOP;

    FOR r IN SELECT sequence_name FROM information_schema.sequences WHERE sequence_schema = 'public' LOOP
        EXECUTE 'ALTER SEQUENCE public.' || quote_ident(r.sequence_name) || ' OWNER TO rol_aromitz_gerente;';
    END LOOP;
END $$;