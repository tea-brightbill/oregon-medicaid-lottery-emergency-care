# Base R. Read the accepted threshold estimates and named household covariances.
# Compute the entire supplement before opening either Python output table.
read <- function(f) read.csv(f, stringsAsFactors=FALSE, check.names=FALSE)
base <- read("results/effects.csv")
cv <- read("results/joint_covariance.csv")
dims <- read("results/first_stages.csv")
specs <- c("adjusted","design","person_share")
rows <- terms <- list()
for(s in specs) {
    b <- subset(base,specification==s & estimand=="ITT" & grepl("^ge[1-5]$",outcome))
    n <- subset(dims,specification==s)
    df <- unique(b$df)
    stopifnot(nrow(b)==5, nrow(n)==1, n$persons==24646, length(df)==1, df==n$households-1,df==22187)
    vals <- setNames(b$estimate,b$outcome)
    x <- subset(cv,specification==s)
    getcov <- function(i,j) {
        v <- x$value[x$row==paste0("ge",i) & x$column==paste0("ge",j)]
        stopifnot(length(v)==1L,is.finite(v))
        v
    }
    for(i in 1:5) for(j in 1:5) stopifnot(abs(getcov(i,j)-getcov(j,i))<1e-14)
    first <- unname(vals["ge1"])
    vf <- getcov(1,1)
    q <- qt(.025,df,lower.tail=FALSE)
    qsim <- qt(.025/(length(specs)*4),df,lower.tail=FALSE)
    cum <- vr <- cr <- 0
    for(cap in 2:5) {
        added <- unname(vals[paste0("ge",cap)])
        cum <- cum + added
        vr <- vr + getcov(cap,cap)
        if(cap>2) for(j in 2:(cap-1)) vr <- vr + 2*getcov(cap,j)
        cr <- cr + getcov(1,cap)
        totalvar <- vf+vr+2*cr
        gapvar <- vf+vr-2*cr
        terms[[length(terms)+1L]] <- data.frame(specification=s,cap=cap,variance_first=vf*1e6,variance_repeat=vr*1e6,
            cov_first_repeat=cr*1e6,variance_total=totalvar*1e6,variance_gap=gapvar*1e6,added_threshold_effect=added*1000)
        eff <- c(first,cum,first+cum,cum-first)*1000
        sd <- sqrt(c(vf,vr,totalvar,gapvar))*1000
        stopifnot(all(is.finite(sd)),all(sd>0))
        for(i in 1:4) {
            key <- c("first","repeat","total","gap")[i]
            rows[[length(rows)+1L]] <- data.frame(specification=s,cap=cap,component=key,estimate=eff[i],cluster_se=sd[i],
              df=df,t_pointwise=q,lower95=eff[i]-sd[i]*q,upper95=eff[i]+sd[i]*q,
              family_size=if(i==4) 12 else NA,t_simultaneous=if(i==4) qsim else NA,
              lower_family95=if(i==4) eff[i]-sd[i]*qsim else NA,upper_family95=if(i==4) eff[i]+sd[i]*qsim else NA)
        }
    }
}
R <- do.call(rbind,rows)
C <- do.call(rbind,terms)
stopifnot(nrow(R)==48,nrow(C)==12,sum(R$component=="gap")==12)
folder <- "supplement/results"
e <- list()
check <- function(A,file,keys) {
    B <- read(file.path(folder,file))
    key <- function(y) do.call(paste,c(y[keys],sep="/"))
    stopifnot(setequal(names(A),names(B)), !anyDuplicated(key(A)),!anyDuplicated(key(B)), setequal(key(A),key(B)))
    B <- B[match(key(A),key(B)),]
    for(k in setdiff(names(A),keys)) {
        a <- A[[k]]
        b <- B[[k]]
        stopifnot(identical(is.na(a),is.na(b)))
        tol <- if(k %in% c("family_size","df")) 0 else if(startsWith(k,"t_")) 1e-10 else 1e-8
        diff <- max(abs(a-b),na.rm=TRUE)
        stopifnot(is.finite(diff),diff<=tol)
        e[[length(e)+1L]] <<- data.frame(table=file,field=k,values=sum(!is.na(a)),maximum_absolute_error=diff,tolerance=tol)
    }
}
check(R,"cap_effects.csv",c("specification","cap","component"))
check(C,"covariance_terms.csv",c("specification","cap"))
checks <- do.call(rbind,e)
write.csv(checks,file.path(folder,"R_checks.csv"),row.names=FALSE)
print(checks,row.names=FALSE)
cat("PASS",sum(checks$values),"numeric checks, maximum discrepancy",max(checks$maximum_absolute_error),"\n")

