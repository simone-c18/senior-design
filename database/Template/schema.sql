PRAGMA foreign_keys = ON;

CREATE TABLE small_monster_species (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    evolves_from_id INT,
    species_name    VARCHAR(64),
    base_health     INT,
    base_energy     INT,
    base_size       DOUBLE,
    base_weight     DOUBLE,
    base_strength   INT,
    base_speed      INT,
    base_defense    INT,
    health_growth   INT,
    energy_growth   INT,
    size_growth     DOUBLE,
    weight_growth   DOUBLE,
    strength_growth INT,
    speed_growth    INT,
    defense_growth  INT
);




CREATE VIEW ancestry as select
    descendant.id as id,
    descendant.species_name as name,
    ancestor.id as ancestor_id,
    ancestor.species_name as ancestor_name
from
    small_monster_species as descendant
        left join
    small_monster_species as ancestor
        on (ancestor.id = descendant.evolves_from_id)
;

CREATE TABLE small_monster_type (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name       VARCHAR(64)
);


CREATE TABLE small_monster_species_type_link (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    species_id      INT,
    type_id         INT 
);



CREATE TABLE collector (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    name                VARCHAR(64),
    email               VARCHAR(64),
    password            VARCHAR(64),
    number_of_monsters  INT,
    number_of_battles   INT
);

CREATE TABLE region (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            VARCHAR(64),
    baseLvl         INT

);

CREATE TABLE small_monster_actual (
    id              INTEGER PRIMARY KEY  AUTOINCREMENT,
    owner_id        int,
    species_id      int,
    level           integer,
    experience      integer,
    current_health  integer,
    max_health      integer,
    current_energy  integer,
    max_energy      integer,
    actual_size     double,
    actual_weight   double,
    actual_strength double,
    actual_speed    double,

    FOREIGN KEY (owner_id) REFERENCES collector(id),
    FOREIGN KEY (species_id) REFERENCES small_monster_species(id)
);

ALTER TABLE small_monster_actual ADD COLUMN actual_name VARCHAR(64);


CREATE TABLE monster_region_link (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    region_id       INT,
    species_id      INT,
    spawn_rate DOUBLE CHECK (spawn_rate BETWEEN 0 AND 1),


    FOREIGN KEY (region_id) REFERENCES region(id),
    FOREIGN KEY (species_id) REFERENCES small_monster_species(id)
);



CREATE VIEW current_owner as select
    actual.id as id,
    actual.actual_name as name,
    actual.owner_id as owner_id,
    collector.name as owner_name
from
    small_monster_actual as actual
        left join
    collector as collector
        on (collector.id = actual.owner_id)
        
;