INSERT INTO small_monster_species (
    evolves_from_id,
    species_name,
    base_health,
    base_energy,
    base_size,
    base_weight,
    base_strength,
    base_speed,
    base_defense,
    health_growth,
    energy_growth,
    size_growth,
    weight_growth,
    strength_growth,
    speed_growth,
    defense_growth
) VALUES (
    0,
    'Charmander',
    50,
    200,
    1.0,
    18.0,
    20.0,
    10,
    50,
    5,
    10,
    0.05,
    0.05,
    1,
    2,
    2
);

INSERT INTO small_monster_species (
    evolves_from_id,
    species_name,
    base_health,
    base_energy,
    base_size,
    base_weight,
    base_strength,
    base_speed,
    base_defense,
    health_growth,
    energy_growth,
    size_growth,
    weight_growth,
    strength_growth,
    speed_growth,
    defense_growth
) VALUES (
    0,
    'Oshawott',
    100,
    400,
    1.0,
    40.0,
    40.0,
    30,
    50,
    15,
    20,
    0.05,
    0.05,
    2,
    4,
    4
);

INSERT INTO small_monster_species (
    evolves_from_id,
    species_name,
    base_health,
    base_energy,
    base_size,
    base_weight,
    base_strength,
    base_speed,
    base_defense,
    health_growth,
    energy_growth,
    size_growth,
    weight_growth,
    strength_growth,
    speed_growth,
    defense_growth
) VALUES (
    0,
    'Treeko',
    100,
    400,
    1.0,
    40.0,
    40.0,
    30,
    50,
    15,
    20,
    0.05,
    0.05,
    2,
    4,
    4
);

INSERT INTO small_monster_species (
    evolves_from_id,
    species_name,
    base_health,
    base_energy,
    base_size,
    base_weight,
    base_strength,
    base_speed,
    base_defense,
    health_growth,
    energy_growth,
    size_growth,
    weight_growth,
    strength_growth,
    speed_growth,
    defense_growth
) VALUES (
    0,
    'Froakie',
    100,
    400,
    1.0,
    40.0,
    40.0,
    30,
    50,
    15,
    20,
    0.05,
    0.05,
    2,
    4,
    4
);

INSERT INTO small_monster_species (
    evolves_from_id,
    species_name,
    base_health,
    base_energy,
    base_size,
    base_weight,
    base_strength,
    base_speed,
    base_defense,
    health_growth,
    energy_growth,
    size_growth,
    weight_growth,
    strength_growth,
    speed_growth,
    defense_growth
) VALUES (
    0,
    'Pikachu',
    100,
    400,
    1.0,
    40.0,
    40.0,
    30,
    50,
    15,
    20,
    0.05,
    0.05,
    2,
    4,
    4
);

INSERT INTO collector (
    name,
    email,
    password,
    number_of_monsters,
    number_of_battles
) values (
    'Ash Ketchum',
    'AshKetchum@example.com',
    'password123',
    3,
    0
);

INSERT INTO collector (
    name,
    email,
    password,
    number_of_monsters,
    number_of_battles
) values (
    'Gary Oak',
    'GaryOak@example.com',
    'password124',
    2,
    0
);


INSERT INTO small_monster_type (
    type_name
) values (
    'Water'
);

INSERT INTO small_monster_type (
    type_name
) values (
    'Fire'
);

INSERT INTO small_monster_type (
    type_name
) values (
    'Grass'
);
INSERT INTO small_monster_type (
    type_name
) values (
    'Electric'
);






-- Charmander , fire type
INSERT INTO small_monster_species_type_link (
    species_id,
    type_id
) values (1, 2);

-- Oshawott , water type
INSERT INTO small_monster_species_type_link (
    species_id,
    type_id
) values (2, 1);

-- Treeko , grass type
INSERT INTO small_monster_species_type_link (
    species_id,
    type_id
) values (3, 3);

-- Froakie , water type
INSERT INTO small_monster_species_type_link (
    species_id,
    type_id
) values (4, 1);

-- Pikachu , electric type
INSERT INTO small_monster_species_type_link (
    species_id,
    type_id
) values (5, 4);



-- Ash Ketchum Pokemon
INSERT INTO small_monster_actual (
    owner_id,
    species_id,
    level,
    experience,
    current_health,
    max_health,
    current_energy,
    max_energy,
    actual_size,
    actual_weight,
    actual_strength,
    actual_speed,
    actual_name
) values (
    1,
    5,
    20,
    500,
    100,
    100,
    500,
    500,
    30,
    50,
    15,
    20,
    'Pikachu'
);
INSERT INTO small_monster_actual (
    owner_id,
    species_id,
    level,
    experience,
    current_health,
    max_health,
    current_energy,
    max_energy,
    actual_size,
    actual_weight,
    actual_strength,
    actual_speed,
    actual_name
) values (
    1,
    2,
    5,
    500,
    100,
    100,
    500,
    500,
    30,
    50,
    15,
    20,
    'Osha'
);
INSERT INTO small_monster_actual (
    owner_id,
    species_id,
    level,
    experience,
    current_health,
    max_health,
    current_energy,
    max_energy,
    actual_size,
    actual_weight,
    actual_strength,
    actual_speed,
    actual_name
) values (
    1,
    3,
    20,
    500,
    100,
    100,
    500,
    500,
    30,
    50,
    15,
    20,
    'Treeko'
);
-- Gary oak pokemon
INSERT INTO small_monster_actual (
    owner_id,
    species_id,
    level,
    experience,
    current_health,
    max_health,
    current_energy,
    max_energy,
    actual_size,
    actual_weight,
    actual_strength,
    actual_speed,
    actual_name
) values (
    2,
    1,
    20,
    500,
    100,
    100,
    500,
    500,
    30,
    50,
    15,
    20,
    'Charmander'
);

Insert INTO small_monster_actual (
    owner_id,
    species_id,
    level,
    experience,
    current_health,
    max_health,
    current_energy,
    max_energy,
    actual_size,
    actual_weight,
    actual_strength,
    actual_speed,
    actual_name
) values (
    2,
    4,
    20,
    500,
    100,
    100,
    500,
    500,
    30,
    50,
    15,
    20,
    'Froakie'
);




INSERT INTO region (
    name,
    baseLvl
) values (
    'Kanto',
    10
);
INSERT INTO region (
    name,
    baseLvl
) values (
    'Hoenn',
    20
);
INSERT INTO region (
    name,
    baseLvl
) values (
    'Unova',
    25
);
INSERT INTO region (
    name,
    baseLvl
) values (
    'Kalos',
    12
);


-- Charmader in Kanto
INSERT INTO monster_region_link (
    region_id,
    species_id,
    spawn_rate
) values (
    1,
    1,
    0.5
);
-- Oshawott in Unova
INSERT INTO monster_region_link (
    region_id,
    species_id,
    spawn_rate
) values (
    4,
    3,
    0.3
);
-- Treeko in Hoenn
INSERT INTO monster_region_link (
    region_id,
    species_id,
    spawn_rate
) values (
    3,
    2,
    0.6
);
-- Froakie in Kalos
INSERT INTO monster_region_link (
    region_id,
    species_id,
    spawn_rate
) values (
    4,
    4,
    0.7
);
-- Pikachu in Kanto
INSERT INTO monster_region_link (
    region_id,
    species_id,
    spawn_rate
) values (
    1,
    5,
    0.4
);



