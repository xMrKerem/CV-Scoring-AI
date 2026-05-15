@echo off
title InternGuard AI Training Pipeline
setlocal

echo ==========================================
echo InternGuard AI Training Pipeline Starting
echo ==========================================
echo.

cd /d %~dp0

echo Hangi modeli eğitmek istiyorsun?
echo [1] Sadece CV modeli
echo [2] Sadece Rapor modeli
echo [3] İkisi de
echo.
set /p TRAIN_CHOICE=Seçimin (1/2/3):

if "%TRAIN_CHOICE%"=="1" goto :train_cv_only
if "%TRAIN_CHOICE%"=="2" goto :train_report_only
if "%TRAIN_CHOICE%"=="3" goto :train_all

echo Geçersiz seçim yaptın.
goto :error

:train_cv_only
if exist ml\models\cv\cv_quality_model.pkl del /f /q ml\models\cv\cv_quality_model.pkl
if exist ml\models\cv\cv_domain_model.pkl del /f /q ml\models\cv\cv_domain_model.pkl

echo [-----] Hazırlık tamamlandı
echo [1/2] Generating synthetic CV data...
py ml\data\cv\generate_synthetic_cv.py
if errorlevel 1 goto :error
echo [##---] Synthetic CV data hazır

echo.
echo [2/2] Training CV models...
py ml\train\train_cv.py
if errorlevel 1 goto :error
echo [#####] CV training tamamlandı
goto :success

:train_report_only
if exist ml\models\report\report_quality_model.pkl del /f /q ml\models\report\report_quality_model.pkl
if exist ml\models\report\anomaly_detection.pkl del /f /q ml\models\report\anomaly_detection.pkl

echo [-----] Hazırlık tamamlandı
echo [1/2] Generating synthetic report data...
py ml\data\report\generate_synthetic_rep.py
if errorlevel 1 goto :error
echo [##---] Synthetic report data hazır

echo.
echo [2/2] Training report models...
py ml\train\train_report.py
if errorlevel 1 goto :error
echo [#####] Report training tamamlandı
goto :success

:train_all
if exist ml\models\cv\cv_quality_model.pkl del /f /q ml\models\cv\cv_quality_model.pkl
if exist ml\models\cv\cv_domain_model.pkl del /f /q ml\models\cv\cv_domain_model.pkl
if exist ml\models\report\report_quality_model.pkl del /f /q ml\models\report\report_quality_model.pkl
if exist ml\models\report\anomaly_detection.pkl del /f /q ml\models\report\anomaly_detection.pkl

echo [-----] Hazırlık tamamlandı
echo [1/4] Generating synthetic CV data...
py ml\data\cv\generate_synthetic_cv.py
if errorlevel 1 goto :error
echo [#----] Synthetic CV data hazır

echo.
echo [2/4] Generating synthetic report data...
py ml\data\report\generate_synthetic_rep.py
if errorlevel 1 goto :error
echo [##---] Synthetic report data hazır

echo.
echo [3/4] Training CV models...
py ml\train\train_cv.py
if errorlevel 1 goto :error
echo [####-] CV training tamamlandı

echo.
echo [4/4] Training report models...
py ml\train\train_report.py
if errorlevel 1 goto :error
echo [#####] Report training tamamlandı
goto :success

:success

echo.
echo ==========================================
echo Training pipeline completed successfully.
echo ==========================================
pause
exit /b 0

:error
echo.
echo ==========================================
echo Training pipeline failed.
echo Check the error messages above.
echo ==========================================
pause
exit /b 1
