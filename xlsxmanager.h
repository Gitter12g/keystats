#ifndef XLSXMANAGER_H
#define XLSXMANAGER_H

#include <QObject>
#include <QList>
#include <QDate>
#include <QString>
#include "daystats.h"

class XlsxManager : public QObject
{
    Q_OBJECT
public:
    explicit XlsxManager(QObject *parent = nullptr);

    QString filePath() const { return m_filePath; }
    void setFilePath(const QString &path) { m_filePath = path; }

    QList<DayStats> loadRecentDays(int days);
    bool saveDay(const DayStats &stats);

private:
    QString m_filePath;
};

#endif // XLSXMANAGER_H
