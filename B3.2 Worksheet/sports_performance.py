from abc import ABC, abstractmethod


class BiometricSensor:
    def __init__(self, athlete):
        if not isinstance(athlete, Athlete):
            raise TypeError("A sensor must belong to an athlete.")
        self.__athlete = athlete
        self.__heartRate = 70
        self.__oxygenSaturation = 98.0

    def updateReadings(self, heartRate, oxygenSaturation):
        if heartRate <= 0 or oxygenSaturation < 0 or oxygenSaturation > 100:
            raise ValueError("Invalid biometric readings.")
        self.__heartRate = heartRate
        self.__oxygenSaturation = oxygenSaturation

    def getReadings(self):
        return (f"Heart rate: {self.__heartRate} bpm | "
                f"Oxygen saturation: {self.__oxygenSaturation:.1f}%")


class Athlete(ABC):
    def __init__(self, athleteId, fullName):
        self._athleteId = athleteId
        self._fullName = fullName
        self._fatigueIndex = 0.0
        self._hydrationLevel = 100.0
        self._totalTrainingLoad = 0.0
        self._observers = []
        self.__sensor = BiometricSensor(self)

    @abstractmethod
    def calculateTrainingLoad(self, durationMinutes):
        pass

    @abstractmethod
    def getPerformanceReport(self):
        pass

    def getFullName(self):
        return self._fullName

    def getFatigueIndex(self):
        return self._fatigueIndex

    def getTotalTrainingLoad(self):
        return self._totalTrainingLoad

    def registerObserver(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def removeObserver(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def updateFatigue(self, change):
        self._fatigueIndex = max(0.0, min(100.0, self._fatigueIndex + change))
        if change > 0 and self._fatigueIndex > 85.0:
            for observer in self._observers:
                observer.update(self)

    def rest(self, durationMinutes):
        if durationMinutes < 0:
            raise ValueError("Rest duration cannot be negative.")
        self.updateFatigue(-durationMinutes * 0.2)

    def updateHydration(self, waterMl):
        if waterMl < 0:
            raise ValueError("Water amount cannot be negative.")
        self._hydrationLevel = min(100.0, self._hydrationLevel + waterMl / 50.0)

    def updateBiometrics(self, heartRate, oxygenSaturation):
        self.__sensor.updateReadings(heartRate, oxygenSaturation)

    def recordTraining(self, durationMinutes):
        load = self.calculateTrainingLoad(durationMinutes)
        self._totalTrainingLoad += load
        self._hydrationLevel = max(0.0, self._hydrationLevel - durationMinutes * 0.2)
        self.updateFatigue(load / 5.0)
        return load

    def getBasicReport(self):
        return (f"{self._fullName} ({self._athleteId}) | "
                f"Fatigue: {self._fatigueIndex:.1f}% | "
                f"Hydration: {self._hydrationLevel:.1f}% | "
                f"{self.__sensor.getReadings()} | "
                f"Total load: {self._totalTrainingLoad:.2f}")


class EnduranceRunner(Athlete):
    def __init__(self, athleteId, fullName, vo2Max, preferredPaceMinPerKm):
        super().__init__(athleteId, fullName)
        if vo2Max <= 0 or preferredPaceMinPerKm <= 0:
            raise ValueError("VO2 max and pace must be positive.")
        self._vo2Max = vo2Max
        self._preferredPaceMinPerKm = preferredPaceMinPerKm
        self._vo2Used = vo2Max * 0.75

    def setVo2Used(self, vo2Used):
        if vo2Used < 0 or vo2Used > self._vo2Max:
            raise ValueError("VO2 used must be between zero and VO2 max.")
        self._vo2Used = vo2Used

    def calculateTrainingLoad(self, durationMinutes):
        if durationMinutes < 0:
            raise ValueError("Training duration cannot be negative.")
        utilization = self._vo2Used / self._vo2Max
        return (2 ** (durationMinutes / 30.0) - 1) * utilization ** 2 * 100

    def getPerformanceReport(self):
        return (f"Runner | {self.getBasicReport()} | VO2 max: {self._vo2Max} | "
                f"VO2 used: {self._vo2Used:.1f} | "
                f"Pace: {self._preferredPaceMinPerKm} min/km")


class Weightlifter(Athlete):
    def __init__(self, athleteId, fullName, oneRepMaxKg, weightClassKg):
        super().__init__(athleteId, fullName)
        if oneRepMaxKg <= 0 or weightClassKg <= 0:
            raise ValueError("One-rep max and weight class must be positive.")
        self._oneRepMaxKg = oneRepMaxKg
        self._weightClassKg = weightClassKg
        self._sets = 0
        self._reps = 0
        self._weightUsedKg = 0.0

    def recordSession(self, sets, reps, weightUsedKg=None):
        if weightUsedKg is None:
            weightUsedKg = self._oneRepMaxKg * 0.75
        if sets <= 0 or reps <= 0 or weightUsedKg <= 0:
            raise ValueError("Sets, reps, and weight must be positive.")
        self._sets = sets
        self._reps = reps
        self._weightUsedKg = weightUsedKg

    def calculateTrainingLoad(self, durationMinutes):
        if durationMinutes < 0:
            raise ValueError("Training duration cannot be negative.")
        intensity = self._weightUsedKg / self._oneRepMaxKg
        return self._sets * self._reps * intensity ** 2 * (durationMinutes / 30.0) * 10

    def getPerformanceReport(self):
        return (f"Weightlifter | {self.getBasicReport()} | "
                f"One-rep max: {self._oneRepMaxKg} kg | "
                f"Weight class: {self._weightClassKg} kg | "
                f"Session: {self._sets} sets x {self._reps} reps "
                f"at {self._weightUsedKg:.1f} kg")


class TrainingSquad:
    def __init__(self, name):
        self._name = name
        self._athletes = []

    def getName(self):
        return self._name

    def getAthletes(self):
        return self._athletes.copy()

    def addAthlete(self, athlete):
        if athlete not in self._athletes:
            self._athletes.append(athlete)

    def removeAthlete(self, athlete):
        if athlete in self._athletes:
            self._athletes.remove(athlete)


class MedicalStaffObserver:
    def __init__(self, name):
        self._name = name

    def update(self, athlete):
        print(f"ALERT for {self._name}: {athlete.getFullName()} has "
              f"fatigue of {athlete.getFatigueIndex():.1f}%.")


class PerformanceAnalyticsHub:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._squads = []
        return cls._instance

    def addSquad(self, squad):
        if squad not in self._squads:
            self._squads.append(squad)

    def getFacilityReport(self):
        athletes = []
        totalLoad = 0.0
        totalFatigue = 0.0
        highRisk = 0
        for squad in self._squads:
            for athlete in squad.getAthletes():
                if athlete not in athletes:
                    athletes.append(athlete)
                    totalLoad += athlete.getTotalTrainingLoad()
                    totalFatigue += athlete.getFatigueIndex()
                    if athlete.getFatigueIndex() > 85.0:
                        highRisk += 1
        averageFatigue = 0.0
        if len(athletes) > 0:
            averageFatigue = totalFatigue / len(athletes)
        return (f"Facility report\nSquads: {len(self._squads)}\n"
                f"Unique athletes: {len(athletes)}\nTotal training load: {totalLoad:.2f}\n"
                f"Average fatigue: {averageFatigue:.1f}%\nHigh-risk athletes: {highRisk}")


class AthleteFactory:
    def createAthlete(self, sportType, id, name):
        sportType = sportType.lower().strip()
        if sportType == "runner":
            return EnduranceRunner(id, name, 60.0, 4.5)
        if sportType == "weightlifter":
            return Weightlifter(id, name, 120.0, 81.0)
        raise ValueError("Sport must be runner or weightlifter.")


def main():
    print("TEST 1: Abstract class")
    try:
        Athlete("A0", "Test Athlete")
    except TypeError:
        print("Athlete cannot be created directly.")

    print("\nTEST 2: Factory and inheritance")
    factory = AthleteFactory()
    runner = factory.createAthlete("runner", "R1", "Alex Morgan")
    lifter = factory.createAthlete("weightlifter", "W1", "Sam Lee")
    print(type(runner).__name__, "is an Athlete:", isinstance(runner, Athlete))
    print(type(lifter).__name__, "is an Athlete:", isinstance(lifter, Athlete))

    print("\nTEST 3: Composition and independent sensor readings")
    runner.updateBiometrics(150, 98.0)
    lifter.updateBiometrics(115, 99.0)
    print(runner.getPerformanceReport())
    print(lifter.getPerformanceReport())

    print("\nTEST 4: Both recordSession calls")
    lifter.recordSession(3, 8)
    print(lifter.getPerformanceReport())
    lifter.recordSession(4, 6, 80.0)
    print(lifter.getPerformanceReport())

    print("\nTEST 5: Register medical observers")
    doctor = MedicalStaffObserver("Dr. Patel")
    physio = MedicalStaffObserver("Physio Chen")
    runner.registerObserver(doctor)
    runner.registerObserver(physio)
    lifter.registerObserver(doctor)
    print("Runner has two observers. Weightlifter has one observer.")

    print("\nTEST 6: Squad aggregation and polymorphism")
    mixedSquad = TrainingSquad("Mixed Training")
    recoverySquad = TrainingSquad("Recovery")
    mixedSquad.addAthlete(runner)
    mixedSquad.addAthlete(lifter)
    for athlete in mixedSquad.getAthletes():
        print(f"{athlete.getFullName()} 30-minute load: "
              f"{athlete.calculateTrainingLoad(30):.2f}")
        athlete.recordTraining(30)
        print(athlete.getPerformanceReport())

    print("\nTEST 7: Exponential duration and higher VO2 utilization")
    print(f"Runner load at 30 minutes: {runner.calculateTrainingLoad(30):.2f}")
    print(f"Runner load at 60 minutes: {runner.calculateTrainingLoad(60):.2f}")
    runner.setVo2Used(54.0)
    print(f"Runner load at 90% VO2 utilization for 30 minutes: "
          f"{runner.calculateTrainingLoad(30):.2f}")

    print("\nTEST 8: Rest and hydration")
    runner.rest(10)
    runner.updateHydration(250)
    print(runner.getPerformanceReport())

    print("\nTEST 9: Observer threshold")
    runner.updateFatigue(85.0 - runner.getFatigueIndex())
    print(f"Fatigue: {runner.getFatigueIndex():.1f}%. No alert at exactly 85%.")
    runner.updateFatigue(1.0)

    print("\nTEST 10: Transfer an existing athlete")
    mixedSquad.removeAthlete(runner)
    recoverySquad.addAthlete(runner)
    print(mixedSquad.getName(), "athletes:", len(mixedSquad.getAthletes()))
    print(recoverySquad.getName(), "athletes:", len(recoverySquad.getAthletes()))
    print("Same athlete after transfer:", recoverySquad.getAthletes()[0] is runner)

    print("\nTEST 11: Singleton and facility report")
    hub = PerformanceAnalyticsHub()
    secondHub = PerformanceAnalyticsHub()
    hub.addSquad(mixedSquad)
    hub.addSquad(recoverySquad)
    print("Both hub variables share one instance:", hub is secondHub)
    print(secondHub.getFacilityReport())

    print("\nTEST 12: Fatigue limits")
    runner.updateFatigue(50.0)
    print(f"Fatigue cannot exceed 100%: {runner.getFatigueIndex():.1f}%")
    runner.rest(1000)
    print(f"Fatigue cannot fall below 0%: {runner.getFatigueIndex():.1f}%")


if __name__ == "__main__":
    main()
