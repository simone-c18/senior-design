
--#region Select Queries

--  Need to create quaries for retrieving and sending information

SELECT
    userId,
    userName
FROM
    User as user
WHERE
    user.userId = @user_id;

-- Getting settings for a given user
SELECT
    settings.autoplayEnabled,
    settings.playDuration,
    settings.activitySensitivity
FROM
    Settings as settings
WHERE
    settings.userId = @user_id
;


-- Getting pet information for a given user and pet
SELECT
    pet.name,
    pet.birthday,
    pet.description
FROM
    Pet as pet
WHERE
    pet.userId = @user_id
    AND pet.petId = @pet_id
;


-- Getting activity information for a given pet and activity
SELECT
    activity.activityId,
    activity.modelVersionId,
    activity.activityType,
    activity.startTime,
    activity.endTime,
    activity.duration,
    activity.location,
    activity.confidenceScore,
    activity.referenceFrame
FROM
    Activity as activity
WHERE
    activity.petId = @pet_id
    AND activity.activityId = @activity_id
;



-- Decision log for a given pet, activity, and model version
SELECT
    decisionLog.timestamp,
    decisionLog.decision
FROM
    DecisionLog as decisionLog
WHERE
    decisionLog.petId = @pet_id
    AND decisionLog.activityId = @activity_id
    AND decisionLog.modelVersionId = @modelVersion_id;

-- Getting toy activation info from decision log id
SELECT
    toyActivation.activationId,
    toyActivation.startTime,
    toyActivation.endTime,
    toyActivation.status,
    toyActivation.activationType
FROM
    ToyActivation as toyActivation

WHERE
    toyActivation.decisionLogId = @decisionLog_id
;
--#endregion Basic table queries


--#region Insert Queries

-- Insert information into the user table
-- INSERT INTO User(
--     userId,
--     userName
-- )
-- VALUES(
--     @user_id,
--     @user_name
-- );

-- Insert information into the pet table
INSERT INTO Pet(
    userId,
    name,
    birthday,
    description
)
VALUES(
    @user_id,
    @name,
    @birthday,
    @description
);

-- Insert information into the activity table
INSERT INTO Activity (
    petId,
    modelVersionId,
    activityType,
    startTime,
    endTime,
    duration,
    location,
    confidenceScore,
    referenceFrame
);
VALUES(
    @pet_id,
    @modelVersion_id,
    @activity_type,
    @start_time,
    @end_time,
    @duration,
    @location,
    @confidence_score,
    @reference_frame
);

-- Insert information into the settings table
INSERT INTO Settings(
    userId,
    autoplayEnabled,
    playDuration,
    activitySensitivity
)
VALUES(
    @user_id,
    @autoplay_enabled,
    @play_duration,
    @activity_sensitivity
);

-- Insert information into the model version table
INSERT INTO ModelVersion(
    versionName,
    modelType,
    deploymentDate,
    description
)
VALUES(
    @version_name,
    @model_type,
    @deployment_date,
    @description
);

-- Insert information into decision log table
INSERT INTO DecisionLog(
    decisionLogId,
    petId,
    activityId,
    modelVersionId,
    timestamp,
    decision
)
VALUES(
    @decisionLog_id,
    @pet_id,
    @activity_id,
    @modelVersion_id,
    @timestamp,
    @decision
);

-- Insert information into the toy activation table
INSERT INTO ToyActivation(
    decisionLogId,
    startTime,
    endTime,
    status,
    activationType
)
VALUES(
    @decisionLog_id,
    @start_time,
    @end_time,
    @status,
    @activation_type
);
--#endregion Insert Queries

--#region Update Queries
-- Update Information in the user table
UPDATE User
SET
    userName = @user_name
WHERE
    userId = @user_id;



-- Update Information in the pet table
UPDATE Pet
SET
    name = @name,
    birthday = @birthday,
    description = @description
WHERE
    petId = @pet_id;

-- Update Information in the activity table
UPDATE Activity
SET
    activityType = @activity_type,
    startTimestamp = @start_timestamp,
    stopTimestamp = @stop_timestamp,
    duration = @duration,
    location = @location,
    confidenceScore = @confidence_score,
    referenceFrame = @reference_frame
WHERE
    activityId = @activity_id;

-- Update Information in the settings table
UPDATE Settings
SET
    autoplayEnabled = @autoplay_enabled,
    playDuration = @play_duration,
    activitySensitivity = @activity_sensitivity
WHERE
    settingsId = @settings_id;

-- Update Information in the model version table
UPDATE ModelVersion
SET
    versionName = @version_name,
    modelType = @model_type,
    deploymentDate = @deployment_date,
    description = @description
WHERE
    modelVersionId = @modelVersion_id;

-- Update Information in the decision log table
UPDATE DecisionLog
SET
    petId = @pet_id,
    activityId = @activity_id,
    modelVersionId = @modelVersion_id,
    timestamp = @timestamp,
    decision = @decision
WHERE
    decisionLogId = @decisionLog_id;

-- Update Information in the toy activation table
UPDATE ToyActivation
SET
    decisionLogId = @decisionLog_id,
    startTimestamp = @start_timestamp,
    stopTimestamp = @stop_timestamp,
    status = @status,
    activationType = @activation_type
WHERE
    activationId = @activation_id;
    

--#endregion Update Queries



-- #region App specific queries
-- Query for activity calendar
SELECT
    activityId,
    activityType,
    startTimestamp,
    stopTimestamp,
    duration
FROM
    Activity
WHERE
    petId = @pet_id
    AND startTimestamp >= @start_date
    AND stopTimestamp <= @end_date
ORDER BY 
    startTimestamp
;


-- #endregion App specific queries
