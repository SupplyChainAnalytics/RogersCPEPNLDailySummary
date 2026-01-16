USE [CTDI]
GO

/****** Object:  StoredProcedure [dbo_RogersCPEPNLDailySummary].[USP_TransferDataFromStagingToDBO]   ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO


CREATE PROCEDURE [dbo_RogersCPEPNLDailySummary].[USP_TransferDataFromStagingToDBO]
    @ProcessName NVARCHAR(700),
    @FileName NVARCHAR(700)
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        -- Basic validation
        IF (@ProcessName IS NULL OR LTRIM(RTRIM(@ProcessName)) = '')
        BEGIN
            RAISERROR('ProcessName cannot be NULL or empty.', 16, 1);
            RETURN;
        END

        IF (@FileName IS NULL OR LTRIM(RTRIM(@FileName)) = '')
        BEGIN
            RAISERROR('FileName cannot be NULL or empty.', 16, 1);
            RETURN;
        END


		IF ((SELECT COUNT(*) FROM [dbo].[Logs_CTDI_Files] WHERE [FileName] = @FileName) = 0)
        BEGIN
			-- Insert new record
			INSERT INTO [dbo].[Logs_CTDI_Files] ([ProcessName], [FileName])
			VALUES (@ProcessName, @FileName);    

			DECLARE @FileID INT = (SELECT ID FROM [dbo].[Logs_CTDI_Files] WHERE [FileName] = @FileName )

			INSERT INTO [dbo_RogersCPEPNLDailySummary].[3PL.Pallet.Transfer] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[3PL.Pallet.Transfer];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[Auction.Disposal.Yorkmills] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[Auction.Disposal.Yorkmills];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[CPE.NonConform] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[CPE.NonConform];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[CPE.Owner.Transfer] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[CPE.Owner.Transfer];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[ERP.Cycle.Count] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[ERP.Cycle.Count];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[Kitting] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[Kitting];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[O5.Failed.Order.Cancellation] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[O5.Failed.Order.Cancellation];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[PNL.CPE.Quarantine.Transaction.] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[PNL.CPE.Quarantine.Transaction.];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[PNL.CPE.Receiving.Cost] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[PNL.CPE.Receiving.Cost];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[PNL.CPE.Shipping.Summary] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[PNL.CPE.Shipping.Summary];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[Refurb.Testing.Transaction.Cost] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[Refurb.Testing.Transaction.Cost];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[Test.Fail.Remote] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[Test.Fail.Remote];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[Test.Stage.Transaction.Cost] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[Test.Stage.Transaction.Cost];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[VinlyWrap_CoverChange] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[VinlyWrap_CoverChange];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[XRE.Firmware.Upgrade] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[XRE.Firmware.Upgrade];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[EWAN] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[EWAN];
			INSERT INTO [dbo_RogersCPEPNLDailySummary].[CPE.HERO] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[CPE.HERO];
            INSERT INTO [dbo_RogersCPEPNLDailySummary].[Mixed Accessory Receiving] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[Mixed Accessory Receiving];
            INSERT INTO [dbo_RogersCPEPNLDailySummary].[Rogers PID Conversion] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[Rogers PID Conversion];
            INSERT INTO [dbo_RogersCPEPNLDailySummary].[WIRELESS RETURNS IN CPE] SELECT *,@FileID FROM [staging_RogersCPEPNLDailySummary].[WIRELESS RETURNS IN CPE];
        END
	END TRY
    BEGIN CATCH
        -- Handle errors gracefully
        DECLARE @ErrMsg NVARCHAR(4000) = ERROR_MESSAGE();
        DECLARE @ErrSeverity INT = ERROR_SEVERITY();
        DECLARE @ErrState INT = ERROR_STATE();

        RAISERROR(@ErrMsg, @ErrSeverity, @ErrState);
    END CATCH
END
GO


