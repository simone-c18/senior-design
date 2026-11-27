SELECT
    s.species_name,
    t.type_name
FROM
    small_monster_species as s
        left join
    small_monster_species_type_link as l
        on (s.id = l.species_id)
        left join
    small_monster_type as t
        on (t.id = l.type_id)
;




SELECT
    descendant.id as id,
    descendant.species_name as name,
    ancestor.id as ancestor_id,
    ancestor.species_name as ancestor_name,
    descendant.base_health as base_health
FROM
    small_monster_species as descendant
        left join
    small_monster_species as ancestor
        on (ancestor.id = descendant.evolves_from_id)
;


-- Return all small monsters owned by a collector
-- SET @collector_id = 1;
-- Instead you need to set this variable in the console

SELECT
    collector.id AS collector_id,
    collector.name AS collector_name,
    actual.id AS monster_id,
    actual.actual_name AS monster_name,
    actual.level AS monster_level
FROM
    collector as collector
        left join
    small_monster_actual as actual
        on (collector.id = actual.owner_id)
WHERE
    collector.id = @collector_id
;

-- Return all small monsters in a given region
--SET @region_id = 1;
-- Instead you need to set this variable in the console

SELECT
    region.id as region_id,
    region.name as region_name,
    species.id as species_id,
    species.species_name as species_name,
    link.id as link_id,
    link.spawn_rate as spawn_rate
FROM
    monster_region_link as link
        left join
    region as region
        on (region.id = link.region_id)
        left join
    small_monster_species as species
        on (species.id = link.species_id)
Where
    region.id = @region_id
;


-- Return all regions where we can find small monsters that are the same species as the ones owned by a given collector
-- SET @collector_id = 1;
-- Instead you need to set this variable in the console
SELECT
    collector.id as collector_id,
    collector.name as collector_name,
    actual.id as monster_id,
    actual.actual_name as monster_name,
    actual.level as monster_level,
    species.id as species_id,
    species.species_name as species_name,
    link.id as link_id,
    link.spawn_rate as spawn_rate,
    region.id as region_id,
    region.name as region_name
FROM
    collector as collector
        inner join
    small_monster_actual as actual
        on (collector.id = actual.owner_id)
        inner join
    small_monster_species as species
        on (actual.species_id = species.id)
        inner join
    monster_region_link as link
        on (link.species_id = species.id)
        inner join
    region as region
        on (region.id = link.region_id)
    
Where  
    collector.id = @collector_id


;


