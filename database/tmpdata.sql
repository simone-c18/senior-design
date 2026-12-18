INSERT INTO user
(
    user_id,
    username
)
VALUES
(
    1,
    'example_user'
);

INSERT INTO settings
(
    settingsId,                     
    userId,
    autoplayEnabled,
    playDuration,
    activitySensitivity
)
VALUES
(
    1,
    1,
    true,
    30,
    'medium'
);

INSERT INTO pet
(
    petId,                     
    userId,
    name,
    birthday,
    description
)
VALUES
(
    1,
    1,
    'Fluffy cat',
    '2020-01-01',
    'Brown with some light spots, fluffy, blue eyes.'
);

INSERT INTO activity
(
    activityId,
    petId,
    modelVersionId,
    activityType,
    startTime,
    endTime,
    duration,
    location,
    confidenceScore,

)
VALUES
(
    1,
    1,
    1,
    'playing',
    '2024-06-01 10:00:00',
    '2024-06-01 10:30:00',
    30,
    'living room',
    0.95
);


INSERT INTO modelVersion
(
    modelVersionId,
    versionName,
    modelType,
    deploymentDate,
    description
)
VALUES
(
    1,
    'v1.0',
    'activity recognition',
    '2024-06-01',
    'Initial version of the model.'
);

INSERT INTO decisionLog
(
    decisionLogId,
    petId,
    activityId,
    modelVersionId,
    timestamp,
    decisionType
)
VALUES
(
    1,
    1,
    1,
    1,
    '2024-06-01 10:35:00',
    'approved'
);

INSERT INTO toyActivation
(
    activationId,
    decisionId,
    startTime,
    endTime,
    status,
    activationType
)
VALUES
(
    1,
    1,
    '2024-06-01 10:40:00',
    '2024-06-01 10:50:00',
    'completed',
    'automatic'
);



-- This is an example data set usually youll have to create inserts as data comes in from the app.
-- This is just to show how the tables are related and how to insert data into them.