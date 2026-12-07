-- tipos compuestos para datos estructurados
create type tipo_nombre as (
    primer_nombre varchar(60),
    apellidop varchar(60),
    apellidom varchar(60)
);

create type tipo_direccion as (
    calle varchar(100),
    numero varchar(20),
    colonia varchar(100),
    ciudad varchar(100)
);

-- tabla base persona
create table persona (
    curp varchar(18) primary key,
    nombre tipo_nombre not null,
    direccion tipo_direccion
);

-- empleados hereda de persona y tiene relacion recursiva con id_supervisor
create table empleados (
    id_empleado serial unique,
    rol varchar(20) not null check (rol in ('cajero', 'barista', 'gerente')),
    salario numeric(10,2) not null check (salario >= 0),
    id_supervisor varchar(18),
    activo boolean not null default true,
    foreign key (id_supervisor) references persona(curp)
) inherits (persona);

-- tabla independiente de bebidas calientes
create table bebidas_calientes (
    id_bebida_caliente serial primary key,
    clave varchar(20) not null unique,
    nombre varchar(100) not null,
    precio_base numeric(8,2) not null check (precio_base > 0),
    stock_unidades int not null check (stock_unidades >= 0),
    temp_servido_c numeric(4,1) not null default 65.0,
    lleva_vaporizador boolean not null default true
);

-- tabla independiente de bebidas frias
create table bebidas_frias (
    id_bebida_fria serial primary key,
    clave varchar(20) not null unique,
    nombre varchar(100) not null,
    precio_base numeric(8,2) not null check (precio_base > 0),
    stock_unidades int not null check (stock_unidades >= 0),
    tipo_hielo varchar(30) not null default 'frappe / triturado',
    vaso_oz int not null default 16 check (vaso_oz > 0)
);

-- tabla independiente de reposteria
create table reposteria (
    id_reposteria serial primary key,
    clave varchar(20) not null unique,
    nombre varchar(100) not null,
    precio_base numeric(8,2) not null check (precio_base > 0),
    stock_unidades int not null check (stock_unidades >= 0),
    porcion_gramos int not null default 120 check (porcion_gramos > 0),
    requiere_horneado boolean not null default false
);

-- tickets o pedidos cobrados en mostrador
create table pedidos (
    id_pedido serial primary key,
    folio varchar(25) not null unique,
    fecha_hora timestamp not null default current_timestamp,
    id_empleado int not null references empleados(id_empleado),
    total_base numeric(10,2) not null default 0 check (total_base >= 0),
    total_extras numeric(10,2) not null default 0 check (total_extras >= 0),
    total_final numeric(10,2) not null default 0 check (total_final >= 0)
);

-- detalle del pedido (id_mongo enlaza con el documento de extras en mongodb)
create table detalle_pedido (
    id_detalle serial primary key,
    id_pedido int not null references pedidos(id_pedido) on delete cascade,
    tipo_menu varchar(20) not null check (tipo_menu in ('bebida_caliente', 'bebida_fria', 'reposteria')),
    id_item int not null,
    cantidad int not null check (cantidad > 0),
    precio_base_unitario numeric(8,2) not null check (precio_base_unitario > 0),
    costo_extras_unitario numeric(8,2) not null default 0 check (costo_extras_unitario >= 0),
    subtotal_base numeric(10,2) not null check (subtotal_base >= 0),
    subtotal_extras numeric(10,2) not null default 0 check (subtotal_extras >= 0),
    subtotal_linea numeric(10,2) not null check (subtotal_linea >= 0),
    id_mongo varchar(64)
);

-- indices para acelerar consultas por fecha, pedido y menu
create index idx_pedidos_fecha on pedidos(fecha_hora);
create index idx_detalle_pedido on detalle_pedido(id_pedido);
create index idx_detalle_menu_item on detalle_pedido(tipo_menu, id_item);

-- procedimiento transaccional para cobrar y registrar un pedido segun el menu elegido
create or replace procedure sp_registrar_pedido_cafe(
    p_id_empleado int,
    p_folio varchar(25),
    p_tipo_menu varchar(20),
    p_id_item int,
    p_cantidad int,
    p_costo_extras_unitario numeric(8,2),
    p_id_mongo varchar(64) default null
)
language plpgsql
as $$
declare
    v_precio_base numeric(8,2);
    v_stock_actual int;
    v_activo boolean;
    v_sub_base numeric(10,2);
    v_sub_extras numeric(10,2);
    v_total_linea numeric(10,2);
    v_id_pedido int;
begin
    -- valida que la cantidad sea positiva
    if p_cantidad is null or p_cantidad <= 0 then
        raise exception 'la cantidad debe ser mayor a cero';
    end if;

    -- valida que el costo de extras no sea negativo
    if p_costo_extras_unitario is null or p_costo_extras_unitario < 0 then
        raise exception 'el costo de extras no puede ser negativo';
    end if;

    -- verifica que el empleado exista y este activo
    select activo into v_activo
    from empleados
    where id_empleado = p_id_empleado;

    if not found or not v_activo then
        raise exception 'empleado % no encontrado o inactivo', p_id_empleado;
    end if;

    -- busca precio y stock en la tabla correspondiente al menu y bloquea la fila
    if p_tipo_menu = 'bebida_caliente' then
        select precio_base, stock_unidades
        into v_precio_base, v_stock_actual
        from bebidas_calientes
        where id_bebida_caliente = p_id_item
        for update;
    elsif p_tipo_menu = 'bebida_fria' then
        select precio_base, stock_unidades
        into v_precio_base, v_stock_actual
        from bebidas_frias
        where id_bebida_fria = p_id_item
        for update;
    elsif p_tipo_menu = 'reposteria' then
        select precio_base, stock_unidades
        into v_precio_base, v_stock_actual
        from reposteria
        where id_reposteria = p_id_item
        for update;
    else
        raise exception 'tipo de menu no valido: %', p_tipo_menu;
    end if;

    if not found then
        raise exception 'item % no encontrado en %', p_id_item, p_tipo_menu;
    end if;

    -- valida que haya suficiente inventario
    if v_stock_actual < p_cantidad then
        raise exception 'stock insuficiente para item % en % (disponible: %, solicitado: %)',
            p_id_item, p_tipo_menu, v_stock_actual, p_cantidad;
    end if;

    -- calcula importes de producto base y de extras
    v_sub_base := round(v_precio_base * p_cantidad, 2);
    v_sub_extras := round(p_costo_extras_unitario * p_cantidad, 2);
    v_total_linea := round(v_sub_base + v_sub_extras, 2);

    -- descuenta stock en la tabla del menu correspondiente
    if p_tipo_menu = 'bebida_caliente' then
        update bebidas_calientes
        set stock_unidades = stock_unidades - p_cantidad
        where id_bebida_caliente = p_id_item;
    elsif p_tipo_menu = 'bebida_fria' then
        update bebidas_frias
        set stock_unidades = stock_unidades - p_cantidad
        where id_bebida_fria = p_id_item;
    elsif p_tipo_menu = 'reposteria' then
        update reposteria
        set stock_unidades = stock_unidades - p_cantidad
        where id_reposteria = p_id_item;
    end if;

    -- guarda cabecera del pedido y detalle del renglon
    insert into pedidos (folio, id_empleado, total_base, total_extras, total_final)
    values (p_folio, p_id_empleado, v_sub_base, v_sub_extras, v_total_linea)
    returning id_pedido into v_id_pedido;

    insert into detalle_pedido (
        id_pedido, tipo_menu, id_item, cantidad,
        precio_base_unitario, costo_extras_unitario,
        subtotal_base, subtotal_extras, subtotal_linea,
        id_mongo
    )
    values (
        v_id_pedido, p_tipo_menu, p_id_item, p_cantidad,
        v_precio_base, p_costo_extras_unitario,
        v_sub_base, v_sub_extras, v_total_linea,
        p_id_mongo
    );

exception
    when others then
        -- revierte la transaccion ante cualquier error
        raise exception 'error en transaccion de cobro: %', sqlerrm;
end;
$$;