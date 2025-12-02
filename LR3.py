import matplotlib.pyplot as pyplot
import control.matlab as matlab
import control as ctrl
import math
import colorama as color
import numpy
import numpy as np

generatorUnit = "Генератор"
turbineUnit = "Турбина"
executiveDevUnit = "Исполнительное устройство"
elements = [executiveDevUnit, turbineUnit, generatorUnit]

pdController = "ПД регулятор"
pidController = "ПИД регулятор"

def getUnit(name):
    needNewChoice = True
    while needNewChoice:
        print(color.Style.RESET_ALL)
        needNewChoice = False
        if name == generatorUnit:
            t = input("Пожалуйста введитте коэффициент T для элемента - " + name + ": ")
            if t.isdigit():
                t = int(t)
                if t == 0:
                    print(color.Fore.RED + '\nВведен ноль.' + '\nПожалуйста введите числовое значение!')
                    needNewChoice = True
                else:
                    unit = matlab.tf([1], [t, 1])
            else:
                print(color.Fore.RED + '\nПожалуйста введите числовое значение!')
                needNewChoice = True
        else:
            k = input("Пожалуйста введитте коэффициент k для элемента - " + name + ": ")
            t = input("Пожалуйста введитте коэффициент T для элемента - " + name + ": ")
            if k.replace(".", "", 1).isdigit() and t.replace(".", "", 1).isdigit():
                k = float(k)
                t = float(t)
                if k == 0 or t == 0:
                    print(color.Fore.RED + '\nВведен ноль.' + '\nПожалуйста введите числовые значения!')
                    needNewChoice = True
                else:
                    if name == turbineUnit or name == executiveDevUnit:
                        unit = matlab.tf([k], [t, 1])
                    else:
                        print(color.Fore.RED + '\nОшибка выбора звена')
                        break
            else:
                print(color.Fore.RED + '\nПожалуйста введите числовые значения!')
                needNewChoice = True
    return unit

def getController(name):
    needNewChoice = True
    while needNewChoice:
        print(color.Style.RESET_ALL)
        needNewChoice = False
        if name == pdController:
            krp = input("Пожалуйста введитте коэффициент Kрп для элемента - " + name + ": ")
            krd = input("Пожалуйста введитте коэффициент Kрд для элемента - " + name + ": ")
            if krp.replace(".", "", 1).isdigit() and krd.replace(".", "", 1).isdigit():
                krp = float(krp)
                krd = float(krd)
                if krp == 0 or krd == 0:
                    print(color.Fore.RED + '\nВведен ноль.' + '\nПожалуйста введите числовое значение!')
                    needNewChoice = True
                else:
                    unit = krp + matlab.tf([krd, 0], [1])
            else:
                print(color.Fore.RED + '\nПожалуйста введите числовое значение!')
                needNewChoice = True
        elif name == pidController:
            krp = input("Пожалуйста введитте коэффициент Kрп для элемента - " + name + ": ")
            krd = input("Пожалуйста введитте коэффициент Kрд для элемента - " + name + ": ")
            kri = input("Пожалуйста введитте коэффициент Kри для элемента - " + name + ": ")
            if krp.replace(".", "", 1).isdigit() and krd.replace(".", "", 1).isdigit() and kri.replace(".", "", 1).isdigit():
                krp = float(krp)
                krd = float(krd)
                kri = float(kri)
                if krp == 0 or krd == 0 or kri == 0:
                    print(color.Fore.RED + '\nВведен ноль.' + '\nПожалуйста введите числовые значения!')
                    needNewChoice = True
                else:
                    unit = krp + matlab.tf([kri], [1, 0.00000000001]) + matlab.tf([krd, 0], [1])
            else:
                print(color.Fore.RED + '\nПожалуйста введите числовые значения!')
                needNewChoice = True
        else:
            print(color.Fore.RED + '\nОшибка выбора звена')
            break
    return unit


def regulationTimeByPoles(rePoles):
    aMin = max(rePoles)
    regT = 3/abs(aMin)
    print("Время регулирования по корневому методу: tрег = " + str(regT) + " c")


def degreeOscillationByPoles(imPoles, rePoles):
    mMax = 0
    for i in range(0, len(imPoles) - 1, 1):
        m = abs(imPoles[i]/rePoles[i])
        if m > mMax:
            mMax = m
    print("Степень колебательности по корневому методу: mMax = " + str(mMax))
    return mMax


def overRerulationByPoles(mMax):
    sigma = math.exp(-math.pi/mMax)
    print("Перерегулирование по корневому методу: sigma = " + str(sigma))


def degreeAttenuationByPoles(mMax):
    psi = 1-math.exp(-2*math.pi / mMax)
    print("Степень затухания по корневому методу: psi = " + str(psi))


def rootMethod(func):
    print("\nКорневой метод оценки качества ПП\n")
    poles = matlab.pole(func)
    print("Полюса системы: ")
    flg = 0

    rePoles = []
    imPoles = []
    for i in range(0, len(poles), 1):
        print(poles[i])
        num = (poles[i])
        re = num.real
        rePoles.append(re)
        im = num.imag
        imPoles.append(im)
        if re > 0:
            flg = 1

    if flg == 1:
        print("Имеются корни с положительной вещественной частью" + "\nСистема неустойчива" + "\nНевозможно определить показатели качества по корневому методу")
    else:
        print("Система устойчива")
        regulationTimeByPoles(rePoles)
        mMax = degreeOscillationByPoles(imPoles, rePoles)
        overRerulationByPoles(mMax)
        degreeAttenuationByPoles(mMax)
    return imPoles, rePoles


def regulationTimeByFreeq(chart, freeq):
    a0 = chart[0]
    aMaxInd = chart.index(max(chart))

    for i in range(1, len(chart), 1):
        if chart[i] > a0-0.002 and chart[i] < a0+0.002 and i > aMaxInd:
            w = freeq[i]
    regT1 = np.around(2*math.pi/w, 3)
    regT2 = np.around(2*2 * math.pi / w, 3)
    print("Время регулирования по частотному методу: tрег = " + str(regT1) + "-" + str(regT2) + " c")

def oscillationIndexByFreeq(chart):
    aMax = max(chart)
    a0 = chart[0]
    M = np.around(aMax/a0, 3)
    print("Показатель колебательности по частотному методу: M = " + str(M))

def frequencyCharact(function, frequency):
    func = ctrl.bode_plot(function, frequency, plot=False)
    amplFreq = func[0]
    phaseFreq = (func[1] * 180 / math.pi)
    return amplFreq, phaseFreq

def marginFreqCharact(ampl, phase, function):
    print("\nОпределение запаса устойчивости по логарифмическим частотным характеристикам:")
    try:
        gm, pm, sm, wg, wp, ws = ctrl.stability_margins(function)
        print("Запас устойчивости по амплитуде: " + str(20 * np.log10(gm)) + " дБ")
        print("Запас устойчивости по фазе: " + str(pm) + " град")
    except Exception as e:
        print("Не удалось вычислить запасы устойчивости: " + str(e))

def margin(array1, array2, name):
    flg = False
    if name == "фазе":
        for i in range(len(array1)):
            if abs(array1[i] - 1.0) < 0.002:
                margin_val = 180.0 + array2[i]
                if margin_val > 0:
                    print("Запас устойчивости по " + name + " равен: " + str(round(margin_val, 2)))
                    flg = True
                    break
        if not flg:
            print("Система не имеет запаса устойчивости по " + name)
    elif name == "амплитуде":
        for i in range(len(array1)):
            if abs(array1[i] + 180.0) < 0.002:
                if array2[i] <= 0:
                    margin_val = float('inf')
                else:
                    margin_val = -20.0 * np.log10(array2[i])
                if margin_val > 0:
                    print("Запас устойчивости по " + name + " равен: " + str(round(margin_val, 2)))
                    flg = True
                    break
        if not flg:
            print("Система не имеет запаса устойчивости по " + name)

def frequencyMethod(function, freeq):
    print("\nЧастотный метод оценки качества ПП\n")
    result = []
    for i in freeq:
        funct = matlab.freqresp(function, i)
        result.append(abs(funct[0]))

    regulationTimeByFreeq(result, freeq)
    oscillationIndexByFreeq(result)
    [ampl, phase] = frequencyCharact(function, freeq)
    marginFreqCharact(ampl, phase, function)
    return ampl, phase, result

def linearEstimation(chart):
    y = arrayFofiIntegration(chart, "line")
    ql = numpy.trapz(y)/100
    print("Результат линейной интегральной оценки: Qл = " + str(ql))

def modularEstimation(chart):
    y = arrayFofiIntegration(chart, "abs")
    qm = numpy.trapz(y)/100
    print("Результат модульной интегральной оценки: Qm = " + str(qm))

def arrayFofiIntegration(chart, type):
    array = []
    for i in range (0, len(chart), 1):
        if type == "line":
            array.append(chart[len(chart)-1] - chart[i])
        elif type == "abs":
            array.append(abs(chart[len(chart)-1] - chart[i]))
        else:
            print("Ошибка определения типа интегральной оценки!")
    return array

def checkingStability(stepChart, impulseChart):
    flg = True
    extremumIndex = extremumIndexArray(impulseChart)
    extremum = stepChart[extremumIndex[0]]
    for i in range(0, len(extremumIndex), 1):
        if stepChart[extremumIndex[i]] > extremum:
            print("Система не имеет установившегося значения \nОценка данным методом невозможна")
            flg = False
            break
    return flg, extremumIndex

def extremumIndexArray(impulseChart):
    extremumIndex = []
    for i in range(0, len(impulseChart)-1, 1):
        if impulseChart[i-1] > 0 and impulseChart[i+1] < 0:
            if len(extremumIndex) == 0:
                extremumIndex.append(i)
            else:
                if i - extremumIndex[len(extremumIndex)-1] > 2:
                    extremumIndex.append(i)
    return extremumIndex

def integralMethod(stepChart, impulseChart):
    print("\nИнтегральный метод оценки качества ПП\n")
    if checkingStability(stepChart, impulseChart)[0] == True:
        linearEstimation(stepChart)
        modularEstimation(stepChart)

def pointsDeviationArray(stepChart, delta1, delta2):
    pointsDeviation = []
    for i in range(0, len(stepChart)-1, 1):
        if stepChart[i-1] > delta2 and stepChart[i+1] < delta2 or stepChart[i-1] < delta1 and stepChart[i+1] > delta1:
            if len(pointsDeviation) == 0:
                pointsDeviation.append(i)
            else:
                if i - pointsDeviation[len(pointsDeviation)-1] > 2:
                    pointsDeviation.append(i)
    return pointsDeviation

def regulationTimeByDirect(time, pointsDeviation):
    regT = time[pointsDeviation[len(pointsDeviation)-1]]
    print("Время регулирования по прямомй методу: tрег = " + str(regT) + " c")
    return regT

def overRerulationByDirect(stepChart):
    sigma = ((max(stepChart)-stepChart[len(stepChart)-1]) * 100)/stepChart[len(stepChart)-1]
    print("Перерегулирование по прямому методу: sigma = " + str(sigma) + " %")

def oscillationByDirect(regT, time, extremumIndex):
    period = time[extremumIndex[1]] - time[extremumIndex[0]]
    n = regT/period
    print("Колебательность по прямому методу: n = " + str(n))

def degreeAttenuationByDirect(extremumIndex, stepChart):
    psi = ((stepChart[extremumIndex[0]] - stepChart[len(stepChart)-1]) - (stepChart[extremumIndex[1]] - stepChart[len(stepChart)-1])) / (stepChart[extremumIndex[0]] - stepChart[len(stepChart)-1])
    print("Степень затухания по прямому методу: psi = " + str(psi))

def firstMaxBeDirect(stepChart, extremumIndex, time):
    maxA = max(stepChart)
    tMax = time[extremumIndex[0]]
    print("Первый максимум по прямому методу: hmax = " + str(maxA))
    print("Время достажения первого максимума по прямому методу: tmax = " + str(tMax))

def directMethod(xStepChart, yStepChart, impulseChart):
    print("\nПрямой метод оценки качества ПП\n")
    [flg, extremumIndex] = checkingStability(yStepChart, impulseChart)
    if flg == True:
        delta1 = yStepChart[len(yStepChart) - 1] * 0.95
        delta2 = yStepChart[len(yStepChart) - 1] * 1.05
        pointsDeviation = pointsDeviationArray(yStepChart, delta1, delta2)
        regT = regulationTimeByDirect(xStepChart, pointsDeviation)
        overRerulationByDirect(yStepChart)
        oscillationByDirect(regT, xStepChart, extremumIndex)
        degreeAttenuationByDirect(extremumIndex, yStepChart)
        firstMaxBeDirect(yStepChart, extremumIndex, xStepChart)

def qualityAssessement(closedFunc, timeLine, frequencyLine):
    [yStepChart, xStepChart] = matlab.step(closedFunc, timeLine)
    [yImpulseChart, xImpulseChart] = matlab.impulse(closedFunc, timeLine)

    directMethod(xStepChart, yStepChart, yImpulseChart)
    graf("Переходная характеристика", xStepChart, yStepChart, 't, с', 'h(t)', 1)
    [imPoles, rePoles] = rootMethod(closedFunc)
    graf("Полюса системы", rePoles, imPoles, 'Re(λ)', 'Im(λ)', 4)
    [amplLog, phaseLog, ampl] = frequencyMethod(closedFunc, frequencyLine)
    graf("АЧХ", frequencyLine, ampl, 'w, рад/с', 'A(w)', 3)
    graf("ЛАЧХ", frequencyLine, amplLog, 'w, рад/с', 'L(w)', 2)
    graf("ЛФЧХ", frequencyLine, phaseLog, 'w, рад/с', 'fi(w)',  5)
    integralMethod(yStepChart, yImpulseChart)

def graf(title, x, y, xlable, ylable, num):
    pyplot.subplot(2, 3, num)
    pyplot.grid(True)
    axisForPhase = []
    pyplot.title(title, fontsize=9)
    pyplot.ylabel(ylable, fontsize=9)
    pyplot.xlabel(xlable, fontsize=9)
    if title == "Полюса системы":
        pyplot.scatter(x, y, color='r', marker='8')
    else:
        pyplot.plot(x, y, color='r')
    if title == "ЛФЧХ":
        for i in x:
            axisForPhase.append(-180)
        pyplot.plot(x, axisForPhase, color='k')
        pyplot.annotate('fi = -180', xy=(x[0], axisForPhase[0]))

unit1 = getUnit(executiveDevUnit)
unit2 = getUnit(turbineUnit)
unit3 = getUnit(generatorUnit)

print("\nСИСТЕМА БЕЗ РЕГУЛЯТОРА")
startFunc = matlab.series(unit1, unit2, unit3)
closedFunc = matlab.feedback(startFunc,1)
print("\nПередаточная функция системы без регулятора: ")
print(closedFunc)

frequencyLine = []
for i in range(0, 5000, 1):
    frequencyLine.append(i/1000)
timeLine = []
for i in range(0, 10000):
    timeLine.append(i/100)

fig, ax = pyplot.subplots(figsize=(30, 20))
pyplot.subplots_adjust(wspace=0.24, hspace=0.2, left=0.06, right=0.99, top=0.96, bottom=0.06)

qualityAssessement(closedFunc, timeLine, frequencyLine)
pyplot.show()

print("\nСИСТЕМА С ПД РЕГУЛЯТОРОМ")

pdUnit = getController(pdController)
print("\nПередаточная функция ПД регулятора: ")
print(pdUnit)

startFuncPD = matlab.series(pdUnit, unit1, unit2, unit3)
closedFuncPD = matlab.feedback(startFuncPD,1)
print("\nПередаточная функция системы с ПД регулятором: ")
print(closedFuncPD)

fig, ax = pyplot.subplots(figsize=(30, 20))
pyplot.subplots_adjust(wspace=0.24, hspace=0.2, left=0.06, right=0.99, top=0.96, bottom=0.06)

qualityAssessement(closedFuncPD, timeLine, frequencyLine)
pyplot.show()

print("\nСИСТЕМА С ПИД РЕГУЛЯТОРОМ")

pidUnit = getController(pidController)
print("Передаточная функция ПИД регулятора: ")
print(pidUnit)

startFuncPID = matlab.series(pidUnit, unit1, unit2, unit3)
closedFuncPID = matlab.feedback(startFuncPID,1)
print("\nПередаточная функция системы с ПИД регулятором: ")
print(closedFuncPID)

fig, ax = pyplot.subplots(figsize=(30, 20))
pyplot.subplots_adjust(wspace=0.24, hspace=0.2, left=0.06, right=0.99, top=0.96, bottom=0.06)

qualityAssessement(closedFuncPID, timeLine, frequencyLine)
pyplot.show()