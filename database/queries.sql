-- SELECT
--     collector.id as collector_id,
--     collector.name as collector_name,
--     actual.id as monster_id,
--     actual.actual_name as monster_name,
--     actual.level as monster_level,
--     species.id as species_id,
--     species.species_name as species_name,
--     link.id as link_id,
--     link.spawn_rate as spawn_rate,
--     region.id as region_id,
--     region.name as region_name
-- FROM
--     collector as collector
--         inner join
--     small_monster_actual as actual
--         on (collector.id = actual.owner_id)
--         inner join
--     small_monster_species as species
--         on (actual.species_id = species.id)
--         inner join
--     monster_region_link as link
--         on (link.species_id = species.id)
--         inner join
--     region as region
--         on (region.id = link.region_id)
    
-- Where  
--     collector.id = @collector_id


-- ;





--  Need to create quaries for retrieving and sending information
SELECT
    
FROM
    
Where  


;
