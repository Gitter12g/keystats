#ifndef KEYCOUNTER_H
#define KEYCOUNTER_H

#include <QObject>
#include <QQmlEngine>
#include <QHash>
#include <QSet>
#include <QVariantList>
#include <QTimer>
#include <QElapsedTimer>
#include <QDate>
#include "daystats.h"

#ifdef Q_OS_WIN
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <windows.h>
#endif

class XlsxManager;

class KeyCounter : public QObject
{
    Q_OBJECT
    QML_ELEMENT

    Q_PROPERTY(bool recording READ isRecording NOTIFY recordingChanged)
    Q_PROPERTY(int keyboardTotalCount READ keyboardTotalCount NOTIFY keyboardTotalChanged)
    Q_PROPERTY(int mouseLeftCount READ mouseLeftCount NOTIFY mouseLeftChanged)
    Q_PROPERTY(int mouseRightCount READ mouseRightCount NOTIFY mouseRightChanged)
    Q_PROPERTY(int mouseMiddleCount READ mouseMiddleCount NOTIFY mouseMiddleChanged)
    Q_PROPERTY(int mouseTotalCount READ mouseTotalCount NOTIFY mouseTotalChanged)
    Q_PROPERTY(QString elapsedTimeFormatted READ elapsedTimeFormatted NOTIFY elapsedChanged)
    Q_PROPERTY(QVariantList keyData READ keyData NOTIFY keyDataChanged)
    Q_PROPERTY(double mouseLeftFreq READ mouseLeftFreq NOTIFY mouseFreqChanged)
    Q_PROPERTY(double mouseRightFreq READ mouseRightFreq NOTIFY mouseFreqChanged)
    Q_PROPERTY(double mouseMiddleFreq READ mouseMiddleFreq NOTIFY mouseFreqChanged)
    Q_PROPERTY(int uniqueKeys READ uniqueKeys NOTIFY keyDataChanged)
    Q_PROPERTY(bool alwaysOnTop READ alwaysOnTop WRITE setAlwaysOnTop NOTIFY alwaysOnTopChanged)
    Q_PROPERTY(bool autoStartup READ autoStartup WRITE setAutoStartup NOTIFY autoStartupChanged)

public:
    explicit KeyCounter(QObject *parent = nullptr);
    ~KeyCounter() override;

    bool isRecording() const { return m_recording; }
    int keyboardTotalCount() const { return m_totalKeys; }
    int mouseLeftCount() const { return m_leftCount; }
    int mouseRightCount() const { return m_rightCount; }
    int mouseMiddleCount() const { return m_middleCount; }
    int mouseTotalCount() const { return m_leftCount + m_rightCount + m_middleCount; }
    QString elapsedTimeFormatted() const;
    QVariantList keyData() const { return m_keyData; }
    double mouseLeftFreq() const;
    double mouseRightFreq() const;
    double mouseMiddleFreq() const;
    int uniqueKeys() const { return m_keyCounts.size(); }
    bool alwaysOnTop() const { return m_alwaysOnTop; }
    bool autoStartup() const { return m_autoStartup; }

    Q_INVOKABLE void startRecording();
    Q_INVOKABLE void stopRecording();
    Q_INVOKABLE void clearData();
    Q_INVOKABLE bool saveData();
    Q_INVOKABLE void toggleAlwaysOnTop();
    Q_INVOKABLE void toggleAutoStartup();

    void setAlwaysOnTop(bool on);
    void setAutoStartup(bool on);

    static KeyCounter *instance() { return s_instance; }

signals:
    void recordingChanged();
    void keyboardTotalChanged();
    void mouseLeftChanged();
    void mouseRightChanged();
    void mouseMiddleChanged();
    void mouseTotalChanged();
    void elapsedChanged();
    void keyDataChanged();
    void mouseFreqChanged();
    void alwaysOnTopChanged();
    void autoStartupChanged();
    void saveSuccess();
    void saveFailed(const QString &reason);

private:
    void setupHooks();
    void removeHooks();
    void refreshData();
    void onKeyDown(int vkCode);
    void onKeyUp(int vkCode);
    void onMouseDown(int button);
    static QString keyName(int vkCode);

    DayStats buildDayStats() const;
    void loadData();
    void checkMidnight();
    void applyStartupSetting();
    static int findVkCodeByName(const QString &name);

#ifdef Q_OS_WIN
    static LRESULT CALLBACK keyboardProc(int nCode, WPARAM wParam, LPARAM lParam);
    static LRESULT CALLBACK mouseProc(int nCode, WPARAM wParam, LPARAM lParam);
    HHOOK m_keyboardHook = nullptr;
    HHOOK m_mouseHook = nullptr;
#endif

    QTimer *m_refreshTimer;
    QTimer *m_midnightTimer;
    QElapsedTimer m_elapsed;
    qint64 m_pausedMs = 0;
    QHash<int, int> m_keyCounts;
    QSet<int> m_pressedKeys;
    int m_leftCount = 0;
    int m_rightCount = 0;
    int m_middleCount = 0;
    int m_totalKeys = 0;
    bool m_recording = false;
    QVariantList m_keyData;
    bool m_alwaysOnTop = false;
    bool m_autoStartup = false;
    QDate m_currentDate;

    XlsxManager *m_xlsx;

    static KeyCounter *s_instance;
};

#endif // KEYCOUNTER_H
