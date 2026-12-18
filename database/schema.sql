CREATE TABLE User (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        VARCHAR(64) NOT NULL
);

CREATE TABLE Settings (
    settingsId              INTEGER PRIMARY KEY AUTOINCREMENT,
    userId                  INTEGER REFERENCES User(id),
    autoplayEnabled         BOOLEAN NOT NULL,
    playDuration            INTEGER NOT NULL,
    activitySensitivity     VARCHAR(16) NOT NULL,
    FOREIGN KEY (userId)    REFERENCES User(id)
);

CREATE TABLE Pet (
    petId                   INTEGER PRIMARY KEY AUTOINCREMENT,
    userId                  INTEGER REFERENCES User(id),
    name                    VARCHAR(64) NOT NULL,
    birthday                DATE NOT NULL,
    description             TEXT NOT NULL,

    FOREIGN KEY (userId)    REFERENCES User(id)
);

CREATE TABLE Activity 
(
    activityId              INTEGER PRIMARY KEY AUTOINCREMENT,
    petId                   INTEGER REFERENCES Pet(petId),
    modelVersionId          INTEGER REFERENCES ModelVersion(modelVersionId),
    activityType            VARCHAR(32) NOT NULL,
    startTime               TIMESTAMP NOT NULL,
    endTime                 TIMESTAMP NOT NULL,
    duration                INTEGER NOT NULL,
    location                VARCHAR(128) NOT NULL,
    confidenceScore         FLOAT NOT NULL,
    referenceFrame          INTEGER NOT NULL,

    FOREIGN KEY (petId)     REFERENCES Pet(petId),
    FOREIGN KEY (modelVersionId) REFERENCES ModelVersion(modelVersionId)
);

CREATE TABLE ModelVersion 
(
    modelVersionId          INTEGER PRIMARY KEY AUTOINCREMENT,
    versionName             VARCHAR(32) NOT NULL,
    modelType               VARCHAR(32) NOT NULL,
    deploymentDate          DATETIME NOT NULL,
    description             TEXT NOT NULL
);

CREATE TABLE DecisionLog
(
    decisionLogId                   INTEGER PRIMARY KEY AUTOINCREMENT,
    petId                           INTEGER REFERENCES Pet(petId),
    activityId                      INTEGER REFERENCES Activity(activityId),
    modelVersionId                  INTEGER REFERENCES ModelVersion(modelVersionId),
    timestamp                       DATETIME NOT NULL,
    decision                        VARCHAR(32) NOT NULL,

    FOREIGN KEY (modelVersionId)    REFERENCES ModelVersion(modelVersionId),
    FOREIGN KEY (petId)             REFERENCES Pet(petId),
    FOREIGN KEY (activityId)        REFERENCES Activity(activityId)
);

CREATE TABLE ToyActivation
(
    activationId                    INTEGER PRIMARY KEY AUTOINCREMENT,
    decisionLogId                   INTEGER REFERENCES DecisionLog(decisionLogId),
    startTime                       TIMESTAMP NOT NULL,
    endTime                         TIMESTAMP NOT NULL,
    status                          VARCHAR(32) NOT NULL,
    activationType                  VARCHAR(32) NOT NULL,

    FOREIGN KEY (activationId)      REFERENCES ToyActivation(activationId),
    FOREIGN KEY (decisionLogId)     REFERENCES DecisionLog(decisionLogId)
);



-- Need to create views and indexes for performance optimization