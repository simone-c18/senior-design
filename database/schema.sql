CREATE TABLE user (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        VARCHAR(64) NOT NULL
);

CREATE TABLE settings (
    settingsId              INTEGER PRIMARY KEY AUTOINCREMENT,
    userId                  INTEGER FOREIGN KEY REFERENCES user(id),
    autoplayEnabled         BOOLEAN NOT NULL,
    playDuration            INTEGER NOT NULL,
    activitySensitivity     VARCHAR(16) NOT NULL,
    FOREIGN KEY (userId)    REFERENCES user(id)
);

CREATE TABLE pet (
    petId                   INTEGER PRIMARY KEY AUTOINCREMENT,
    userId                  INTEGER FOREIGN KEY REFERENCES user(id),
    name                    VARCHAR(64) NOT NULL,
    birthday                DATE NOT NULL,
    description             TEXT NOT NULL,

    FOREIGN KEY (userId)    REFERENCES user(id)
);

CREATE TABLE activity 
(
    activityId              INTEGER PRIMARY KEY AUTOINCREMENT,
    petId                   INTEGER FOREIGN KEY REFERENCES pet(petId),
    modelVersionId          INTEGER FOREIGN KEY REFERENCES modelVersion(modelVersionId),
    activityType            VARCHAR(32) NOT NULL,
    startTime               TIMESTAMP NOT NULL,
    endTime                 TIMESTAMP NOT NULL,
    duration                INTEGER NOT NULL,
    location                VARCHAR(128) NOT NULL,
    confidenceScore         FLOAT NOT NULL,
    referenceFrame          INTEGER NOT NULL,

    FOREIGN KEY (petId)     REFERENCES pet(petId),
    FOREIGN KEY (modelVersionId) REFERENCES modelVersion(modelVersionId)
);

CREATE TABLE modelVersion 
(
    modelVersionId          INTEGER PRIMARY KEY AUTOINCREMENT,
    versionName             VARCHAR(32) NOT NULL,
    modelType               VARCHAR(32) NOT NULL,
    deploymentDate          DATETIME NOT NULL,
    description             TEXT NOT NULL
);

CREATE TABLE decisionLog
(
    decisionLogId                   INTEGER PRIMARY KEY AUTOINCREMENT,
    petId                           INTEGER FOREIGN KEY REFERENCES pet(petId),
    activityId                      INTEGER FOREIGN KEY REFERENCES activity(activityId),
    modelVersionId                  INTEGER FOREIGN KEY REFERENCES modelVersion(modelVersionId),
    timestamp                       DATETIME NOT NULL,
    decision                        VARCHAR(32) NOT NULL,

    FOREIGN KEY (modelVersionId)    REFERENCES modelVersion(modelVersionId),
    FOREIGN KEY (petId)             REFERENCES pet(petId),
    FOREIGN KEY (activityId)        REFERENCES activity(activityId)
);

CREATE TABLE toyActivation
(
    activationId                    INTEGER PRIMARY KEY AUTOINCREMENT,
    decisionLogId                   INTEGER FOREIGN KEY REFERENCES decisionLog(decisionLogId),
    startTime                       TIMESTAMP NOT NULL,
    endTime                         TIMESTAMP NOT NULL,
    status                          VARCHAR(32) NOT NULL,
    activationType                  VARCHAR(32) NOT NULL,

    FOREIGN KEY (activationId)      REFERENCES toyActivation(activationId),
    FOREIGN KEY (decisionLogId)     REFERENCES decisionLog(decisionLogId)
);



-- Need to create views and indexes for performance optimization